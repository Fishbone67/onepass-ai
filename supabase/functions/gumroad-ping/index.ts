// ============================================================
// OnePass — Gumroad payment ping webhook (Supabase Edge Function).
//
// DEPLOYMENT GATED ON BOSS APPROVAL (task-book part 14). Code is
// complete and testable locally; nothing is deployed from a feature
// branch without sign-off.
//
// Gumroad spec (verified against Gumroad docs, 2026-12):
//   * Ping is a form-encoded POST; it is NOT signed. The standard
//     defense is a long random secret embedded in the ping URL
//     (Gumroad → Settings → Advanced → Ping). We accept it as the
//     `op_ping` (or `token`) QUERY parameter — Gumroad does not send
//     custom form fields, so the secret must travel in the URL.
//   * Amounts are always USD cents regardless of listing currency.
//   * Delivery is at-least-once; ordering is not guaranteed (a refund
//     ping can arrive before its sale ping); failed deliveries are
//     retried 4 times over ~1 hour, then dropped.
//   * "Send test ping" reuses the most recent real sale with test=true.
//   * Gumroad's own guidance: treat the ping as a trigger, not as
//     data — re-fetch the sale via the API when possible.
//
// Required env secrets (supabase secrets set):
//   GUMROAD_PING_SECRET   — shared secret; the ping URL must carry it
//                           as ?op_ping=... (or ?token=...)
//   GUMROAD_SELLER_ID     — expected seller_id from the ping payload
//   GUMROAD_PRODUCT_ID    — expected product id / permalink
//   GUMROAD_ACCESS_TOKEN  — OPTIONAL: when set, every ping is
//                           re-verified against GET /v2/sales/{sale_id}
//                           (treats the ping as a trigger, not data)
//   SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY — provided by the runtime
//
// Flow: verify secret (timing-safe) → [optional API re-verification]
// → verify seller/product → dedup via webhook_events
// unique(provider,event_id,event_type) → topup_confirm() credits the
// wallet exactly once (service role) or marks refunded.
// Zero-advance: no verified ping, no credit.
// ============================================================
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE_ROLE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const PING_SECRET = Deno.env.get("GUMROAD_PING_SECRET") ?? "";
const SELLER_ID = Deno.env.get("GUMROAD_SELLER_ID") ?? "";
const PRODUCT_ID = Deno.env.get("GUMROAD_PRODUCT_ID") ?? "";
const GUMROAD_TOKEN = Deno.env.get("GUMROAD_ACCESS_TOKEN") ?? "";

// timing-safe string compare (both sides padded to the same length)
function safeEqual(a: string, b: string): boolean {
  const ab = new TextEncoder().encode(a);
  const bb = new TextEncoder().encode(b);
  const len = Math.max(ab.length, bb.length);
  let diff = ab.length === bb.length ? 0 : 1;
  for (let i = 0; i < len; i++) {
    diff |= (ab[i] ?? 0) ^ (bb[i] ?? 0);
  }
  return diff === 0;
}

// Optional defense-in-depth: re-fetch the sale from Gumroad's API.
// Returns { ok:true, sale } on 200, { ok:false, retry:boolean } otherwise.
async function verifyWithGumroad(saleId: string) {
  try {
    const res = await fetch(
      `https://api.gumroad.com/v2/sales/${encodeURIComponent(saleId)}`,
      { headers: { Authorization: `Bearer ${GUMROAD_TOKEN}` } },
    );
    if (res.status === 200) {
      const body = await res.json();
      if (body?.sale) return { ok: true as const, sale: body.sale };
      return { ok: false as const, retry: false };
    }
    // 401/404 etc.: token or sale id problem — do not trust the ping
    return { ok: false as const, retry: res.status >= 500 };
  } catch (_e) {
    // network error → transient, let Gumroad retry
    return { ok: false as const, retry: true };
  }
}

Deno.serve(async (req) => {
  if (req.method !== "POST") {
    return new Response("method not allowed", { status: 405 });
  }

  const form = await req.formData().catch(() => null);
  if (!form) return json({ accepted: false, reason: "BAD_FORM" }, 400);

  const url = new URL(req.url);
  // 1. shared-secret gate (cheap first check, before any DB work).
  //    Gumroad sends the secret only via the ping URL query string.
  const givenSecret = url.searchParams.get("op_ping")
    ?? url.searchParams.get("token")
    ?? String(form.get("op_ping") ?? "");
  if (!PING_SECRET || !givenSecret || !safeEqual(givenSecret, PING_SECRET)) {
    return json({ accepted: false, reason: "SECRET_MISMATCH" }, 401);
  }

  const saleId = String(form.get("sale_id") ?? form.get("order_number") ?? "");
  const resourceName = String(form.get("resource_name") ?? "");
  const refunded = String(form.get("refunded") ?? "") === "true";
  const isDispute = String(form.get("dispute") ?? "") === "true"
    || resourceName === "dispute";
  const eventType = refunded || isDispute || resourceName === "refund"
    ? "refund"
    : "sale";
  const isTest = String(form.get("test") ?? "") === "true";
  const sellerId = String(form.get("seller_id") ?? "");
  const productId = String(
    form.get("product_id") ?? form.get("product_permalink") ?? form.get("permalink") ?? "",
  );
  const email = String(form.get("email") ?? "");
  // buyer passes order_no as a custom form field on checkout
  const orderNo = String(form.get("order_no") ?? form.get("custom_order_no") ?? "");
  // Gumroad amounts are USD cents ("price" = total charged)
  const priceCents = form.get("price") ? Number(form.get("price")) : null;
  const currency = form.get("currency") ? String(form.get("currency")) : null;

  const sb = createClient(SUPABASE_URL, SERVICE_ROLE, {
    auth: { persistSession: false },
  });

  // 2. optional API re-verification (treat ping as trigger, not data):
  //    the API record is authoritative for refunded flag and amount.
  let eventType2 = eventType;
  let priceCents2 = priceCents;
  if (GUMROAD_TOKEN && saleId) {
    const v = await verifyWithGumroad(saleId);
    if (!v.ok) {
      return json(
        { accepted: false, reason: "GUMROAD_VERIFY_FAILED", retry: v.retry },
        v.retry ? 500 : 422,
      );
    }
    const sale = v.sale as Record<string, unknown>;
    if (sale.refunded === true) eventType2 = "refund";
    if (typeof sale.price === "number") priceCents2 = sale.price;
  }

  // 3. dedup + confirm in one service-role call (env values verify seller/product)
  const { data, error } = await sb.rpc("gumroad_ping_process", {
    p_event_id: saleId,
    p_event_type: eventType2,
    p_seller_id: sellerId,
    p_product_id: productId,
    p_email: email,
    p_order_no: orderNo || null,
    p_payload: JSON.stringify(Object.fromEntries(form.entries())),
    p_expected_seller: SELLER_ID || null,
    p_expected_product: PRODUCT_ID || null,
    p_amount_cents: priceCents2,
    p_currency: currency,
    p_test: isTest,
  });

  if (error) {
    return json({ accepted: false, reason: "RPC_ERROR", detail: error.message }, 500);
  }
  const result = data as { accepted?: boolean; reason?: string } | null;
  // duplicate = already processed → 200 so Gumroad stops retrying
  if (result?.reason === "DUPLICATE_EVENT") {
    return json(result, 200);
  }
  return json(data, result?.accepted ? 200 : 422);
});

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}
