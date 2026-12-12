-- ============================================================
-- OnePass — User Account System & Dashboard schema
-- Run this in: Supabase Dashboard -> SQL Editor -> New query
-- Safe to re-run: uses IF NOT EXISTS / CREATE OR REPLACE.
-- Row Level Security ensures every user only sees their own data.
-- ============================================================

-- ---------- profiles (extends auth.users) ----------
create table if not exists public.profiles (
  id            uuid primary key references auth.users(id) on delete cascade,
  display_name  text,
  email         text,
  phone         text,
  locale        text default 'en',
  timezone      text,
  notify_email  boolean default true,
  notify_usage  boolean default true,
  created_at    timestamptz not null default now()
);

-- ---------- balances (platform credits, integer cents) ----------
create table if not exists public.balances (
  user_id       uuid primary key references auth.users(id) on delete cascade,
  balance_cents bigint not null default 0 check (balance_cents >= 0),
  currency      text not null default 'USD',
  updated_at    timestamptz not null default now()
);

-- ---------- balance_transactions (every credit / debit) ----------
create table if not exists public.balance_transactions (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  kind          text not null check (kind in ('topup','usage','refund','adjust')),
  amount_cents  bigint not null,             -- positive number; kind decides direction
  balance_after bigint,
  ref_id        text,                        -- e.g. usage_records.id or payment ref
  note          text,
  created_at    timestamptz not null default now()
);
create index if not exists idx_btx_user on public.balance_transactions(user_id, created_at desc);

-- ---------- usage_records (every API call, fully transparent) ----------
create table if not exists public.usage_records (
  id             uuid primary key default gen_random_uuid(),
  user_id        uuid not null references auth.users(id) on delete cascade,
  feature        text not null default 'chat' check (feature in ('chat','image','video','drama','other')),
  model          text not null,
  provider       text,
  input_tokens   bigint default 0,
  output_tokens  bigint default 0,
  cost_usd       numeric(12,6) default 0,
  billing_source text not null default 'platform' check (billing_source in ('platform','byok')),
  status         text not null default 'done' check (status in ('done','running','failed')),
  req_id         text,
  created_at     timestamptz not null default now()
);
create index if not exists idx_usage_user on public.usage_records(user_id, created_at desc);

-- ---------- assets (generated images / videos / drama outputs) ----------
create table if not exists public.assets (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  type          text not null check (type in ('image','video','drama','other')),
  title         text,
  storage_path  text,                        -- supabase storage path or URL
  meta          jsonb default '{}'::jsonb,
  created_at    timestamptz not null default now()
);
create index if not exists idx_assets_user on public.assets(user_id, created_at desc);

-- ---------- generation_jobs (all tasks, re-runnable) ----------
create table if not exists public.generation_jobs (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  feature       text not null default 'chat',
  model         text,
  prompt        text,
  status        text not null default 'running' check (status in ('running','done','failed')),
  result_url    text,
  cost_usd      numeric(12,6),
  created_at    timestamptz not null default now(),
  finished_at   timestamptz
);
create index if not exists idx_jobs_user on public.generation_jobs(user_id, created_at desc);

-- ---------- api_keys (user BYOK vault, encrypted) ----------
create table if not exists public.api_keys (
  id               uuid primary key default gen_random_uuid(),
  user_id          uuid not null references auth.users(id) on delete cascade,
  label            text not null,
  provider         text not null default 'openrouter',
  key_encrypted    bytea not null,           -- encrypt client-side (AES-GCM) or via pgcrypto
  key_hint         text,                     -- e.g. 'sk-or-v…ab12'
  status           text default 'unknown',   -- ok | bad | unknown
  last_checked_at  timestamptz,
  created_at       timestamptz not null default now()
);
create index if not exists idx_keys_user on public.api_keys(user_id);

-- ============================================================
-- Row Level Security: users can only touch their own rows
-- ============================================================
alter table public.profiles            enable row level security;
alter table public.balances            enable row level security;
alter table public.balance_transactions enable row level security;
alter table public.usage_records       enable row level security;
alter table public.assets              enable row level security;
alter table public.generation_jobs     enable row level security;
alter table public.api_keys            enable row level security;

-- profiles: read own, update own
create policy "own profile read"   on public.profiles for select using (auth.uid() = id);
create policy "own profile update" on public.profiles for update using (auth.uid() = id);
-- balances: read own; writes only via service role / SQL
create policy "own balance read"   on public.balances for select using (auth.uid() = user_id);
-- transactions / usage / assets / jobs / keys: full own CRUD
create policy "own btx read"   on public.balance_transactions for select using (auth.uid() = user_id);
create policy "own usage read" on public.usage_records for select using (auth.uid() = user_id);
create policy "own usage ins"  on public.usage_records for insert with check (auth.uid() = user_id);
create policy "own assets all" on public.assets for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own jobs all"   on public.generation_jobs for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "own keys all"   on public.api_keys for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- refund_requests (INTERNAL refund review — admin side only) ----------
-- Users can file a request and read their own; all review/approval happens
-- through the service-role key in the admin console (admin.html).
-- No public refund promises are made anywhere in the user-facing UI.
create table if not exists public.refund_requests (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  payment_ref   text,                          -- order / payment id
  amount_cents  bigint not null,
  reason_code   text not null check (reason_code in
                  ('duplicate_charge','system_failure','minor_mistake',
                   'heavy_use','third_party_reject','violation','other')),
  user_note     text,
  evidence_url  text,
  auto_verdict  text check (auto_verdict in ('approve','reject','review')),
  auto_reason   text,
  status        text not null default 'pending' check (status in ('pending','approved','rejected')),
  admin_note    text,
  processed_by  text,
  processed_at  timestamptz,
  history       jsonb not null default '[]'::jsonb,  -- every action, appended
  created_at    timestamptz not null default now()
);
create index if not exists idx_refund_status on public.refund_requests(status, created_at);
alter table public.refund_requests enable row level security;
create policy "own refund read"   on public.refund_requests for select using (auth.uid() = user_id);
create policy "own refund insert" on public.refund_requests for insert with check (auth.uid() = user_id);
-- No user update/delete policy: review & decisions are admin-only (service role).

-- ============================================================
-- Auto-create profile + balance row for every new user
-- ============================================================
create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, email, phone, display_name)
  values (new.id, new.email, new.phone,
          coalesce(new.raw_user_meta_data->>'full_name', split_part(coalesce(new.email,'user'),'@',1)))
  on conflict (id) do nothing;
  insert into public.balances (user_id, balance_cents) values (new.id, 0)
  on conflict (user_id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- ============================================================
-- Grants: required! Without these the API returns
-- "permission denied for table ..." (42501) for every query.
-- Safe to re-run. RLS policies above still restrict rows.
-- ============================================================
grant select, insert, update, delete on all tables in schema public to anon, authenticated;
grant usage, select on all sequences in schema public to anon, authenticated;
alter default privileges in schema public
  grant select, insert, update, delete on tables to anon, authenticated;
-- service_role: full access (Supabase grants this to the managed role;
-- Edge Functions rely on it for webhook/license writes)
grant all on all tables in schema public to service_role;
grant all on all sequences in schema public to service_role;
alter default privileges in schema public
  grant all on tables to service_role;
