// ============================================================
// OnePass — Gumroad payment ping webhook (Supabase Edge Function).
//
// DEPLOYMENT GATED ON BOSS APPROVAL (task-book part 14). Code is
// complete and testable locally; nothing is deployed from a feature
// branch without sign-off.
//
// Gumroad sends a form-encoded POST ("ping") on every sale/refund.
// Required env secrets (supabase secrets set):
//   GUMROAD_PING_SECRET   — shared secret; Gumroad ping must carry it
//                           as form field "op_ping" (or ?op_ping=)
//   GUMROAD_SELLER_ID     — expected seller_id (e.g. from ping payload)
//   GUMROAD_PRODUCT_ID    — expected product permalink id
//   SUPABASE_SERVICE_ROLE_KEY / SUPABASE_URL — provided by the runtime
//
// Flow: verify secret → verify seller/product → dedup via
// webhook_events unique(provider,event_id) → topup_confirm() credits
// the wallet exactly once (service role). Zero-advance: no verified
// ping, no credit.
// ============================================================
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE_ROLE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const PING_SECRET = Deno.env.get("GUMROAD_PING_SECRET") ?? "";
const SELLER_ID = Deno.env.get("GUMROAD_SELLER_ID") ?? "";
const PRODUCT_ID = Deno.env.get("GUMROAD_PRODUCT_ID") ?? "";

Deno.serve(async (req) => {
  if (req.method !== "POST") {
    return new Response("method not allowed", { status: 405 });
  }

  const form = await req.formData().catch(() => null);
  if (!form) return json({ accepted: false, reason: "BAD_FORM" }, 400);

  // 1. shared-secret gate (cheap first check, before any DB work)
  if (!PING_SECRET || form.get("op_ping") !== PING_SECRET) {
    return json({ accepted: false, reason: "SECRET_MISMATCH" }, 401);
  }

  const saleId = String(form.get("sale_id") ?? form.get("order_number") ?? "");
  const eventType = String(form.get("refunded") ?? "") === "true" || form.get("dispute") === "true"
    ? "refund"
    : "sale";
  const sellerId = String(form.get("seller_id") ?? "");
  const productId = String(form.get("product_id") ?? form.get("permalink") ?? "");
  const email = String(form.get("email") ?? "");
  // buyer passes order_no as a custom form field on checkout
  const orderNo = String(form.get("order_no") ?? form.get("custom_order_no") ?? "");

  const sb = createClient(SUPABASE_URL, SERVICE_ROLE, {
    auth: { persistSession: false },
  });

  // 3. dedup + confirm in one service-role call (env values verify seller/product)
  const { data, error } = await sb.rpc("gumroad_ping_process", {
    p_event_id: saleId,
    p_event_type: eventType,
    p_seller_id: sellerId,
    p_product_id: productId,
    p_email: email,
    p_order_no: orderNo || null,
    p_payload: JSON.stringify(Object.fromEntries(form.entries())),
    p_expected_seller: SELLER_ID || null,
    p_expected_product: PRODUCT_ID || null,
  });

  if (error) {
    return json({ accepted: false, reason: "RPC_ERROR", detail: error.message }, 500);
  }
  return json(data, data?.accepted ? 200 : 422);
});

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}
