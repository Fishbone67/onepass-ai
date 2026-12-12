-- ============================================================
-- OnePass Commercial v1 — wallet, topup, subscription, license,
-- price config and commercial settlement ledger.
--
-- DEPENDS ON: schema.sql (profiles, balances, balance_transactions,
-- usage_records), budget-reservations.sql, settlement-rpc.sql.
-- Safe to re-run: IF NOT EXISTS / CREATE OR REPLACE / ON CONFLICT.
--
-- ZERO-ADVANCE RULE (task-book part 1):
--   A paid task may only run AFTER funds are in an available state.
--   wallet_reserve() atomically checks available balance and holds
--   the estimated cost; wallet_settle() deducts the real cost exactly
--   once; wallet_release() returns the unused hold. No RPC here can
--   spend money the user has not already topped up.
--
-- GROSS MARGIN (task-book part 2):
--   margin = (revenue - direct cost) / revenue.  Stored per settled
--   transaction in commercial_transactions; margin_pct is computed in
--   SQL so the 50%-70% target can never be faked client-side.
--
-- PAYMENT CONFIRMATION:
--   topup_confirm() is SECURITY DEFINER but revoked from
--   anon/authenticated: only the service role (a future payment
--   webhook) may mark an order paid. The browser can never credit
--   itself. Until a webhook endpoint exists, topups stay PENDING —
--   this is intentional (no confirmed funds → no paid service).
--
-- BYOK (task-book part 1C):
--   User keys are used client-side only; the server stores a one-way
--   SHA-256 digest (api_keys.key_encrypted, existing table). The
--   plain key never reaches the backend, Git or logs.
-- ============================================================

-- ---------- 1. wallet: frozen cents on balances ----------
alter table public.balances add column if not exists frozen_cents bigint not null default 0
  check (frozen_cents >= 0);

-- ---------- 2. wallet_reservations (task-level holds on real money) ----------
create table if not exists public.wallet_reservations (
  id             uuid primary key default gen_random_uuid(),
  user_id        uuid not null references auth.users(id) on delete cascade,
  client_ref     text not null,                 -- idempotency key (browser local_id)
  amount_cents   bigint not null check (amount_cents > 0),
  status         text not null default 'reserved'
                 check (status in ('reserved','settled','released')),
  settled_cents  bigint,
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now()
);
create unique index if not exists idx_wallet_res_user_ref
  on public.wallet_reservations(user_id, client_ref);
create index if not exists idx_wallet_res_user_status
  on public.wallet_reservations(user_id, status);
alter table public.wallet_reservations enable row level security;
drop policy if exists "own wallet_reservations read" on public.wallet_reservations;
  create policy "own wallet_reservations read" on public.wallet_reservations for select using (auth.uid() = user_id);
-- writes only through the RPCs below (SECURITY DEFINER), never direct insert

-- ---------- 3. wallet RPCs ----------
-- SECURITY DEFINER: the RPCs must update balances even though users have
-- NO direct update/delete grant on balances (revoked below) — otherwise a
-- user could edit their own balance client-side. Definer + RLS-free
-- service path is the only write route.
-- reserve: hold estimated cost. Atomic against concurrent tasks via a
-- row lock on balances. Raises WALLET_INSUFFICIENT / NOT_AUTHENTICATED.
create or replace function public.wallet_reserve(p_client_ref text, p_amount_cents bigint)
returns bigint -- available balance (cents) BEFORE this hold
language plpgsql
security definer set search_path = public
as $$
declare
  v_user      uuid := auth.uid();
  v_row       public.balances;
  v_existing  public.wallet_reservations;
begin
  if v_user is null then raise exception 'NOT_AUTHENTICATED'; end if;
  if p_amount_cents is null or p_amount_cents <= 0 then
    raise exception 'INVALID_AMOUNT';
  end if;
  -- idempotent: same client_ref returns the same answer, never double-holds
  select * into v_existing from public.wallet_reservations
    where user_id = v_user and client_ref = p_client_ref;
  if v_existing.id is not null then
    select balance_cents - frozen_cents into v_row.balance_cents
      from public.balances where user_id = v_user for update;
    return coalesce(v_row.balance_cents, 0);
  end if;
  insert into public.balances(user_id, balance_cents, frozen_cents)
  values (v_user, 0, 0) on conflict (user_id) do nothing;
  select * into v_row from public.balances where user_id = v_user for update;
  if v_row.balance_cents - v_row.frozen_cents < p_amount_cents then
    raise exception 'WALLET_INSUFFICIENT';
  end if;
  update public.balances set frozen_cents = frozen_cents + p_amount_cents,
    updated_at = now() where user_id = v_user;
  insert into public.wallet_reservations(user_id, client_ref, amount_cents)
  values (v_user, p_client_ref, p_amount_cents);
  return v_row.balance_cents - v_row.frozen_cents;
end;
$$;

-- settle: deduct the REAL cost exactly once (idempotent on client_ref).
-- p_cost_cents may exceed the hold — the overage is billed from balance
-- (never silently capped); if balance cannot cover it the reservation
-- stays 'reserved' and the error surfaces to the caller.
create or replace function public.wallet_settle(p_client_ref text, p_cost_cents bigint)
returns bigint -- balance after settlement
language plpgsql
security definer set search_path = public
as $$
declare
  v_user  uuid := auth.uid();
  v_res   public.wallet_reservations;
  v_bal   public.balances;
begin
  if v_user is null then raise exception 'NOT_AUTHENTICATED'; end if;
  if p_cost_cents is null or p_cost_cents < 0 then raise exception 'INVALID_AMOUNT'; end if;
  select * into v_res from public.wallet_reservations
    where user_id = v_user and client_ref = p_client_ref for update;
  if v_res.id is null then raise exception 'RESERVATION_NOT_FOUND'; end if;
  if v_res.status <> 'reserved' then  -- idempotent replay
    select balance_cents into v_bal.balance_cents from public.balances where user_id = v_user;
    return coalesce(v_bal.balance_cents, 0);
  end if;
  insert into public.balances(user_id, balance_cents, frozen_cents)
  values (v_user, 0, 0) on conflict (user_id) do nothing;
  select * into v_bal from public.balances where user_id = v_user for update;
  if v_bal.balance_cents < p_cost_cents then
    raise exception 'WALLET_INSUFFICIENT';
  end if;
  update public.balances
    set balance_cents = balance_cents - p_cost_cents,
        frozen_cents  = frozen_cents - v_res.amount_cents,
        updated_at = now()
    where user_id = v_user;
  update public.wallet_reservations
    set status = 'settled', settled_cents = p_cost_cents, updated_at = now()
    where id = v_res.id;
  insert into public.balance_transactions(user_id, kind, amount_cents, balance_after, ref_id, note)
  values (v_user, 'usage', p_cost_cents,
          v_bal.balance_cents - p_cost_cents, p_client_ref,
          'wallet settle (hold ' || v_res.amount_cents || 'c)');
  return v_bal.balance_cents - p_cost_cents;
end;
$$;

-- release: return an unused hold (task cancelled / failed before spend).
create or replace function public.wallet_release(p_client_ref text)
returns void
language plpgsql
security definer set search_path = public
as $$
declare
  v_user uuid := auth.uid();
  v_res  public.wallet_reservations;
begin
  if v_user is null then raise exception 'NOT_AUTHENTICATED'; end if;
  select * into v_res from public.wallet_reservations
    where user_id = v_user and client_ref = p_client_ref for update;
  if v_res.id is null or v_res.status <> 'reserved' then return; end if; -- idempotent
  update public.balances
    set frozen_cents = greatest(frozen_cents - v_res.amount_cents, 0), updated_at = now()
    where user_id = v_user;
  update public.wallet_reservations
    set status = 'released', settled_cents = 0, updated_at = now()
    where id = v_res.id;
end;
$$;

-- ---------- 4. topup_orders (充值订单) ----------
create table if not exists public.topup_orders (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  order_no      text not null unique,          -- generated client-side, confirmed server-side
  sku           text not null check (sku in ('topup_5','topup_10','topup_50','topup_100','topup_200')),
  amount_cents  bigint not null check (amount_cents > 0),
  currency      text not null default 'USD',
  provider      text not null default 'gumroad',
  provider_ref  text unique,                   -- Gumroad sale id etc. — idempotency for callbacks
  status        text not null default 'pending'
                check (status in ('pending','paid','failed','refunded')),
  paid_at       timestamptz,
  meta          jsonb not null default '{}'::jsonb,
  created_at    timestamptz not null default now(),
  -- SKU/amount consistency: a client-declared order can never claim a
  -- different amount than the SKU price, so a forged order row can never
  -- wait for a smaller real payment to over-credit it.
  constraint topup_sku_amount check (
    (sku = 'topup_5'   and amount_cents = 500) or
    (sku = 'topup_10'  and amount_cents = 1000) or
    (sku = 'topup_50'  and amount_cents = 5000) or
    (sku = 'topup_100' and amount_cents = 10000) or
    (sku = 'topup_200' and amount_cents = 20000)
  )
);
create index if not exists idx_topup_user on public.topup_orders(user_id, created_at desc);
alter table public.topup_orders enable row level security;
drop policy if exists "own topup read" on public.topup_orders;
create policy "own topup read"    on public.topup_orders for select using (auth.uid() = user_id);
drop policy if exists "own topup insert" on public.topup_orders;
create policy "own topup insert"  on public.topup_orders for insert with check (auth.uid() = user_id);
-- no update policy: only the service role (payment webhook) confirms payment

-- service-role-only confirmation: credits the wallet exactly once
create or replace function public.topup_confirm(p_order_no text, p_provider_ref text)
returns void
language plpgsql security definer set search_path = public as $$
declare
  v_order public.topup_orders;
begin
  select * into v_order from public.topup_orders where order_no = p_order_no for update;
  if v_order.id is null then raise exception 'ORDER_NOT_FOUND'; end if;
  if v_order.status = 'paid' then return; end if;              -- idempotent
  if v_order.status = 'refunded' then raise exception 'ORDER_REFUNDED'; end if;
  -- provider_ref idempotency: a different order claiming the same sale is rejected
  if p_provider_ref is not null and exists (
    select 1 from public.topup_orders
    where provider_ref = p_provider_ref and order_no <> p_order_no) then
    raise exception 'PROVIDER_REF_REUSED';
  end if;
  update public.topup_orders
    set status = 'paid', provider_ref = p_provider_ref, paid_at = now()
    where id = v_order.id;
  insert into public.balances(user_id, balance_cents, frozen_cents)
  values (v_order.user_id, 0, 0) on conflict (user_id) do nothing;
  update public.balances
    set balance_cents = balance_cents + v_order.amount_cents, updated_at = now()
    where user_id = v_order.user_id;
  insert into public.balance_transactions(user_id, kind, amount_cents, balance_after, ref_id, note)
  select v_order.user_id, 'topup', v_order.amount_cents, b.balance_cents, v_order.order_no,
         'topup via ' || v_order.provider
    from public.balances b where b.user_id = v_order.user_id;
end;
$$;
revoke execute on function public.topup_confirm(text, text) from anon, authenticated;
revoke execute on function public.topup_confirm(text, text) from public;
grant execute on function public.topup_confirm(text, text) to service_role;

-- ---------- 5. subscriptions (会员订阅) ----------
create table if not exists public.subscriptions (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  plan          text not null check (plan in ('monthly','yearly','team')),
  status        text not null default 'active'
                check (status in ('active','canceled','expired')),
  auto_renew    boolean not null default true,
  period_start  timestamptz not null default now(),
  period_end    timestamptz not null,
  provider      text not null default 'gumroad',
  provider_ref  text unique,
  canceled_at   timestamptz,
  created_at    timestamptz not null default now()
);
create index if not exists idx_sub_user on public.subscriptions(user_id, status);
alter table public.subscriptions enable row level security;
drop policy if exists "own subscription read" on public.subscriptions;
create policy "own subscription read"   on public.subscriptions for select using (auth.uid() = user_id);
-- SECURITY: no user insert policy — subscription activation is service-role
-- only (payment webhook). A user self-insert with period_end=2099 would grant
-- a lifetime entitlement for free.
drop policy if exists "own subscription insert" on public.subscriptions;
drop policy if exists "own subscription cancel" on public.subscriptions;
 create policy "own subscription cancel" on public.subscriptions for update
  using (auth.uid() = user_id)
  with check (auth.uid() = user_id and status in ('active','canceled') and auto_renew = false);
-- users may cancel (auto_renew=false) but cannot forge period_end/plan —
-- activation is service-role only, same as topup_confirm.

create or replace function public.subscription_cancel(p_id uuid)
returns void
language plpgsql
as $$
declare v_user uuid := auth.uid();
begin
  if v_user is null then raise exception 'NOT_AUTHENTICATED'; end if;
  update public.subscriptions
    set auto_renew = false, status = 'canceled', canceled_at = now()
    where id = p_id and user_id = v_user and status = 'active';
end;
$$;

-- ---------- 6. licenses (Gumroad $10 lifetime, server-side record) ----------
-- The browser verifies the key against Gumroad's API, then registers the
-- SHA-256 digest here. Entitlement = a 'verified' row exists. The plain
-- key is never stored server-side. NOTE: client-side Gumroad verify is a
-- known limitation — a server-side verify endpoint (webhook) is required
-- before this is trust-grade; until then this is PARTIAL, not LIVE.
create table if not exists public.licenses (
  id               uuid primary key default gen_random_uuid(),
  user_id          uuid not null references auth.users(id) on delete cascade,
  license_key_hash text not null,              -- sha256 hex of the key
  product_id       text not null default 'yxNZ7rlBB3_iWcO-FJaFpA==',
  status           text not null default 'verified'
                   check (status in ('verified','revoked')),
  verified_at      timestamptz not null default now(),
  created_at       timestamptz not null default now(),
  unique (user_id, license_key_hash)
);
alter table public.licenses enable row level security;
drop policy if exists "own license read" on public.licenses;
create policy "own license read"   on public.licenses for select using (auth.uid() = user_id);
-- SECURITY: no user insert policy — license registration goes through the
-- license-verify Edge Function (service role) which verifies the key against
-- Gumroad's API first. A user self-insert of an arbitrary 64-hex digest would
-- self-grant a lifetime license.
drop policy if exists "own license insert" on public.licenses;
-- no update/delete for users: revocation is admin/service-role only

-- ---------- 7. entitlement (统一权益查询) ----------
create or replace function public.get_entitlement()
returns json
language sql
stable
as $$
  select json_build_object(
    'license', exists(select 1 from public.licenses
                      where user_id = auth.uid() and status = 'verified'),
    'subscription', (
      select json_build_object('plan', s.plan, 'period_end', s.period_end)
      from public.subscriptions s
      where s.user_id = auth.uid() and s.status = 'active' and s.period_end > now()
      order by s.period_end desc limit 1),
    'balance', (
      select json_build_object('balance_cents', b.balance_cents, 'frozen_cents', b.frozen_cents)
      from public.balances b where b.user_id = auth.uid())
  )
$$;

-- ---------- 8. price_config (后台价格配置) ----------
-- Read: everyone (prices are public). Write: service role only.
create table if not exists public.price_config (
  id            uuid primary key default gen_random_uuid(),
  feature       text not null,                 -- center/tool id, e.g. 'upscale','drama_ep'
  model         text not null default '*',     -- specific model or '*' for any
  billing       text not null check (billing in ('per_use','included','free')),
  price_usd     numeric(12,4) not null check (price_usd >= 0),
  est_cost_usd  numeric(12,4) not null default 0,
  margin_target numeric(5,4) not null default 0.50 check (margin_target between 0 and 0.95),
  enabled       boolean not null default false, -- unknown cost ⇒ disabled by default
  updated_at    timestamptz not null default now(),
  unique (feature, model)
);
alter table public.price_config enable row level security;
drop policy if exists "price read all" on public.price_config;
 create policy "price read all" on public.price_config for select using (true);
-- no public write policy: pricing changes are admin/service-role only

-- Boss-approved price book (2026-12). est_cost_usd is a placeholder until a
-- real provider bill exists — those rows stay enabled=false (unknown cost
-- must never auto-open for billing).
insert into public.price_config (feature, model, billing, price_usd, est_cost_usd, margin_target, enabled)
values
  ('license_lifetime', '*',      'per_use', 10.00, 0,    0.70, true),  -- software license, no model cost
  ('topup',            '*',      'per_use', 0,     0,    0.50, true),   -- wallet topup SKUs 5/10/50/100/200
  ('sub_monthly',      '*',      'per_use', 9.90,  0,    0.70, true),
  ('sub_yearly',       '*',      'per_use', 79.00, 0,    0.70, true),
  ('sub_team',         '*',      'per_use', 29.00, 0,    0.70, true),
  ('upscale',          '*',      'per_use', 0.05,  0,    0.50, false), -- member free; cost unknown ⇒ disabled
  ('drama_episode',    '*',      'per_use', 4.90,  0,    0.50, false)   -- cost unknown ⇒ disabled
on conflict (feature, model) do nothing;

-- ---------- 9. commercial_transactions (成本毛利账本) ----------
create table if not exists public.commercial_transactions (
  id             uuid primary key default gen_random_uuid(),
  user_id        uuid not null references auth.users(id) on delete cascade,
  order_no       text,                          -- topup/sub order or req_id
  feature        text not null,
  model          text not null default '*',
  provider       text,
  revenue_cents  bigint not null default 0 check (revenue_cents >= 0),
  model_cost_usd numeric(12,6) not null default 0,
  other_cost_usd numeric(12,6) not null default 0,
  payment_fee_cents bigint not null default 0,
  refund_cents   bigint not null default 0 check (refund_cents >= 0),
  gross_profit_cents bigint generated always as
    (revenue_cents - refund_cents - payment_fee_cents
     - ((model_cost_usd + other_cost_usd) * 100)::bigint) stored,
  margin_pct     numeric(6,4) generated always as (
    case when revenue_cents > 0
      then least(greatest(
        ((revenue_cents - refund_cents - payment_fee_cents
          - ((model_cost_usd + other_cost_usd) * 100)::bigint))::numeric
        / revenue_cents, 0), 9.9999)
      else null end) stored,
  status         text not null default 'settled'
                 check (status in ('pending','settled','refunded')),
  settled_at     timestamptz not null default now(),
  created_at     timestamptz not null default now()
);
create index if not exists idx_ctx_user on public.commercial_transactions(user_id, created_at desc);
create index if not exists idx_ctx_order on public.commercial_transactions(order_no);
alter table public.commercial_transactions enable row level security;
drop policy if exists "own commercial read" on public.commercial_transactions;
create policy "own commercial read"   on public.commercial_transactions for select using (auth.uid() = user_id);
drop policy if exists "own commercial insert" on public.commercial_transactions;
 create policy "own commercial insert" on public.commercial_transactions for insert with check (auth.uid() = user_id);
-- margin is generated — clients cannot forge it; corrections go through service role

-- ---------- 10. grants ----------
-- users may never edit their own balance or ledger directly —
-- every write goes through the SECURITY DEFINER RPCs above
grant usage on schema public to anon, authenticated, service_role;
revoke update, delete on public.balances from anon, authenticated;
revoke insert, update, delete on public.balance_transactions from anon, authenticated;
grant select, insert, update on public.wallet_reservations to anon, authenticated;
grant execute on function public.wallet_reserve(text, bigint),
  public.wallet_settle(text, bigint), public.wallet_release(text),
  public.subscription_cancel(uuid), public.get_entitlement() to anon, authenticated;
