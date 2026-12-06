# OnePass — Account System & User Dashboard

## What's included

| File | Purpose |
|---|---|
| `app/dashboard.html` | Sign-in page + personal dashboard (overview, balance, usage, assets, history, API keys, settings) |
| `app/auth.js` | Pluggable sign-in adapters + local demo mode + optional Supabase backend. Injects the Sign in / Dashboard button into every landing page nav |
| `app/auth-config.js` | Paste your Supabase URL + anon key here (and provider flags) |
| `app/auth-config.example.js` | Annotated example of a fully configured file |
| `app/schema.sql` | Complete Supabase schema: profiles, balances, balance_transactions, usage_records, assets, generation_jobs, api_keys, refund_requests — all with Row Level Security |
| `app/admin-stats.html` | **Internal** admin stats page (total/daily signups, paid users, revenue placeholder). Gated by `ADMIN_EMAIL` in the file; needs the one-time `get_admin_stats()` SQL shown on the page. Not linked from any public page |
| `app/admin.html` | **Internal** admin console for refund review (auto pre-verdict per the refund standard → human review → 24–48 h SLA badges → full action log). Not linked from any public page; unlocked with `admin.key` from `auth-config.js`. No public refund promises are made anywhere in the user-facing UI |

## Quick start (2 minutes, free)

1. Create a free project at [supabase.com](https://supabase.com).
2. Open **SQL Editor** in the Supabase dashboard, paste the contents of `app/schema.sql`, run it.
3. Copy your project URL and **anon public** key (Settings → API) into `app/auth-config.js`:
   ```js
   supabase: { url: 'https://xxxx.supabase.co', anonKey: 'eyJ...' }
   ```
4. Deploy. Email + password and magic-link sign-in now work for real.

## Sign-in methods

| Method | Status |
|---|---|
| Email + password | ✅ Real, works as soon as Supabase is configured |
| Email magic link | ✅ Real, works as soon as Supabase is configured |
| Google / Apple / GitHub / X / Facebook | Button live; becomes real once you add the provider credentials in Supabase Auth and flip the flag in `auth-config.js` |
| Phone + SMS | Button live; becomes real once an SMS provider (Twilio / MessageBird / Vonage / Textlocal) is connected in Supabase Auth and `sms.provider` is set |
| WhatsApp / WeChat / Telegram | Button shown; needs custom OAuth wiring (no native Supabase provider) — shows "coming soon" until configured |

Without Supabase configuration the whole flow runs in **local demo mode**: accounts and data are stored in the browser, a banner explains this, and every dashboard feature can be tried end to end.

## Data transparency

- **The balance page leads with the user's own API key balance.** When the plain key is available (demo mode), the balance is read live from the provider (OpenRouter `/api/v1/credits`); when a live read isn't possible, the figure is explicitly labelled as an estimate.
- The usage tab carries a **full-transparency statement**: every charge is recorded, and users can verify every spend against their own provider's dashboard — the numbers match exactly.
- `usage_records` stores **every** API call: time, feature (chat / image / video / drama pipeline), model, input/output tokens, cost, status, and whether it was billed from the platform balance (`platform`) or the user's own key (`byok`).
- The dashboard usage tab is filterable by feature / billing source / model and exports CSV.
- BYOK calls made in the chat app (recorded locally in `op_usage_log`) are merged into the usage list and labelled "Your key — billed by the provider".
- The free/paid notice on landing pages **never hardcodes a model count** — the number is read live from the page's own model stat (`dispN` / `#mcount`), so it always matches whatever the site currently shows.

## Security notes

- Row Level Security on every table: users can only read/write their own rows.
- API keys in the vault are stored encrypted (`key_encrypted`); the UI only ever shows a masked hint. For production, encrypt client-side (AES-GCM) or via `pgcrypto` before insert.
- The anon key is public by design — all protection comes from RLS.
