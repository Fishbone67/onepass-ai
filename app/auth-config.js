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

  /* --- OAuth providers (keys configured in the Supabase dashboard,
         listed here just to switch the buttons on) --- */
  oauth: {
    google: false,    /* set true after adding Google credentials in Supabase */
    apple: false,
    github: false,
    twitter: false,   /* X (Twitter) */
    facebook: false
  },

  /* --- SMS provider for phone + code sign-in (Supabase supports
         Twilio / MessageBird / Vonage / Textlocal) --- */
  sms: {
    provider: ''      /* e.g. 'twilio' */
  }
};
