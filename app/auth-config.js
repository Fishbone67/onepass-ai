/* ============================================================
   OnePass auth & backend configuration
   ------------------------------------------------------------
   Fill in the values below and the real account system activates
   automatically. While everything is empty, the site runs in
   LOCAL DEMO MODE (accounts and data live in the browser only).

   1) Create a free project at https://supabase.com
   2) Run app/schema.sql in the Supabase SQL editor
   3) Paste the project URL + anon key here
   4) (Optional) add OAuth provider keys & SMS provider below
   ============================================================ */
window.OP_AUTH_CONFIG = {

  /* --- Supabase (free tier is enough) --- */
  supabase: {
    url: 'https://omdhokzimsgthmyfruek.supabase.co',
    anonKey: 'sb_publishable_6tqfGXP0fPWs-tlLfTGzwQ_1_ARDWBy'  /* publishable key — safe to expose, RLS enforced */
  },

  /* --- Gumroad checkout (payment loop) ---
     topup_permalink: the Gumroad product permalink that sells wallet
     top-ups (e.g. 'yourstore.gumroad.com/l/xyz'). The product MUST have
     a custom field named exactly "order_no" — the billing page opens
     the checkout with that field prefilled so the payment ping can
     match the pending order. Leave '' until the product exists. */
  gumroad: {
    topup_permalink: ''      /* e.g. 'fyuvision.gumroad.com/l/xxxx' */
  },

  /* --- OAuth providers (keys configured in the Supabase dashboard,
         listed here just to switch the buttons on) --- */
  oauth: {
    google: true,     /* Google OAuth — user adds Client ID/Secret in Supabase Auth Providers */
    apple: false,
    github: true,     /* GitHub OAuth — user adds Client ID/Secret in Supabase Auth Providers */
    twitter: false,   /* X (Twitter) — flip to true only after the user registers the X OAuth app (free tier, OAuth 2.0, Read) */
    facebook: false
  },

  /* --- SMS provider for phone + code sign-in (Supabase supports
         Twilio / MessageBird / Vonage / Textlocal) --- */
  sms: {
    provider: ''      /* e.g. 'twilio' */
  }
};
