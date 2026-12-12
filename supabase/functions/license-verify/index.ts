// ============================================================
// OnePass — license activation (Supabase Edge Function).
//
// DEPLOYMENT GATED ON BOSS APPROVAL (same gate as gumroad-ping).
// Code is complete and testable locally; nothing is deployed from a
// feature branch without sign-off.
//
// Replaces the old client-side flow (browser called Gumroad's API
// directly and inserted into public.licenses). That flow let any user
// self-grant a license by inserting an arbitrary 64-hex digest.
//
// Flow:
//   1. Require a valid Supabase session (Authorization: Bearer <jwt>).
//      Unauthenticated → 401. The license is bound to auth.uid().
//   2. Verify the license key against Gumroad's API
//      (POST /v2/licenses/verify). The server holds the access token.
//   3. On success, upsert a row in public.licenses as SERVICE ROLE,
//      storing only the SHA-256 digest of the key — never the key.
//
// Required env secrets (supabase secrets set):
//   GUMROAD_LICENSE_TOKEN — access token with license verification scope
//   GUMROAD_PRODUCT_ID    — expected product id / permalink
//   SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY — provided by the runtime
// ============================================================
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SERVICE_ROLE = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const GUMROAD_TOKEN = Deno.env.get("GUMROAD_LICENSE_TOKEN") ?? "";
const PRODUCT_ID = Deno.env.get("GUMROAD_PRODUCT_ID") ?? "";

// sha256 hex of the license key — the plain key is never stored
async function sha256Hex(s: string): Promise<string> {
  const digest = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(s),
  );
  return Array.from(new Uint8Array(digest)).map((b) =>
    b.toString(16).padStart(2, "0")
  ).join("");
}

// Gumroad license verification (server-side; token stays on the server)
async function verifyWithGumroad(licenseKey: string) {
  try {
    const body = new URLSearchParams({
      product_id: PRODUCT_ID,
      license_key: licenseKey,
    });
    const res = await fetch("https://api.gumroad.com/v2/licenses/verify", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${GUMROAD_TOKEN}`,
        "content-type": "application/x-www-form-urlencoded",
      },
      body,
    });
    if (res.status === 200) {
      const data = await res.json();
      if (data?.success === true) return { ok: true as const, data };
      return { ok: false as const, reason: "LICENSE_INVALID" };
    }
    if (res.status === 404) return { ok: false as const, reason: "LICENSE_INVALID" };
    if (res.status === 401) return { ok: false as const, reason: "GUMROAD_AUTH_FAILED" };
    return { ok: false as const, reason: "GUMROAD_VERIFY_FAILED" };
  } catch (_e) {
    return { ok: false as const, reason: "GUMROAD_UNREACHABLE" };
  }
}

Deno.serve(async (req) => {
  if (req.method !== "POST") {
    return json({ ok: false, reason: "METHOD_NOT_ALLOWED" }, 405);
  }

  // 1. authenticate the caller (fail-closed)
  const authHeader = req.headers.get("Authorization") ?? "";
  const jwt = authHeader.replace(/^Bearer\s+/i, "");
  if (!jwt) return json({ ok: false, reason: "NOT_AUTHENTICATED" }, 401);

  const sb = createClient(SUPABASE_URL, SERVICE_ROLE, {
    auth: { persistSession: false },
  });
  const { data: userData, error: userErr } = await sb.auth.getUser(jwt);
  if (userErr || !userData?.user) {
    return json({ ok: false, reason: "NOT_AUTHENTICATED" }, 401);
  }
  const userId = userData.user.id;

  const payload = await req.json().catch(() => null);
  const licenseKey = String(payload?.license_key ?? "").trim();
  if (!licenseKey) return json({ ok: false, reason: "LICENSE_KEY_REQUIRED" }, 400);

  if (!GUMROAD_TOKEN || !PRODUCT_ID) {
    // not configured → fail closed, never trust the client
    return json({ ok: false, reason: "NOT_CONFIGURED" }, 503);
  }

  // 2. verify the key against Gumroad
  const v = await verifyWithGumroad(licenseKey);
  if (!v.ok) {
    const status = v.reason === "GUMROAD_AUTH_FAILED" ||
        v.reason === "GUMROAD_VERIFY_FAILED" || v.reason === "GUMROAD_UNREACHABLE"
      ? 502
      : 422;
    return json({ ok: false, reason: v.reason }, status);
  }

  // 3. register the license (service role), digest only
  const keyHash = await sha256Hex(licenseKey);
  const { error: upsertErr } = await sb.from("licenses").upsert({
    user_id: userId,
    license_key_hash: keyHash,
    product_id: PRODUCT_ID,
    status: "verified",
    verified_at: new Date().toISOString(),
  }, { onConflict: "user_id,license_key_hash" });

  if (upsertErr) {
    return json({ ok: false, reason: "DB_WRITE_FAILED", detail: upsertErr.message }, 500);
  }

  return json({ ok: true });
});

function json(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json" },
  });
}
