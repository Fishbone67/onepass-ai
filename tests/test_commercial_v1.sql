-- ============================================================
-- OnePass commercial-v1 — real SQL tests (local Postgres 16).
-- Simulates Supabase auth.uid() via current_setting('app.user_id').
-- Covers task-book part 12 zero-advance rules 1/2/5/6 + idempotency,
-- margin math, RLS isolation. Run: psql -v ON_ERROR_STOP=1 -f this
-- ============================================================
create or replace function auth.uid() returns uuid language sql stable as $$
  select nullif(current_setting('app.user_id', true), '')::uuid
$$;

-- two test users
insert into auth.users(id, email) values
  ('11111111-1111-1111-1111-111111111111','a@test.local'),
  ('22222222-2222-2222-2222-222222222222','b@test.local')
on conflict do nothing;

-- run everything below as a REAL non-superuser role so that RLS and
-- privilege revocations are actually exercised (not bypassed)

-- cleanup from any previous run (service-role context, RLS bypassed by owner)
delete from public.commercial_transactions where order_no like 'ord_t%';
delete from public.topup_orders where order_no like 'ord_t%';
delete from public.wallet_reservations where client_ref like 't%';
delete from public.balance_transactions where ref_id like 't%' or ref_id like 'ord_t%';
delete from public.licenses where license_key_hash = repeat('a',64);
delete from public.balances where user_id in
  ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');

set role authenticated;

-- ---------- T1: no payment → paid task cannot reserve (zero-advance #1) ----------
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
do $$ begin
  begin
    perform public.wallet_reserve('t1_ref', 100);
    raise exception 'T1 FAIL: reserve succeeded with zero balance';
  exception when insufficient_privilege then raise exception 'T1 FAIL: wrong error';
  when sqlstate 'P0001' then
    if sqlerrm like '%WALLET_INSUFFICIENT%' then raise notice 'T1 PASS: WALLET_INSUFFICIENT';
    else raise exception 'T1 FAIL: %', sqlerrm; end if;
  end;
end $$;

-- ---------- T2: topup_confirm is NOT callable by users (zero-advance #4) ----------
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('11111111-1111-1111-1111-111111111111','ord_t2','topup_5',500);
do $$ begin
  begin
    perform public.topup_confirm('ord_t2','prov_ref_t2');
    raise exception 'T2 FAIL: user confirmed own topup';
  exception when insufficient_privilege then raise notice 'T2 PASS: topup_confirm revoked from users';
  when undefined_function then raise notice 'T2 PASS: topup_confirm revoked from users';
  when sqlstate '42501' then raise notice 'T2 PASS: topup_confirm revoked from users';
  end;
end $$;

-- ---------- T3: service-role confirm credits wallet exactly once ----------
set role service_role;
select set_config('app.user_id','', false); -- service role context
select public.topup_confirm('ord_t2','prov_ref_t2');
select public.topup_confirm('ord_t2','prov_ref_t2'); -- replay must be a no-op
set role authenticated;
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
do $$
declare v bigint;
begin
  select balance_cents into v from public.balances where user_id = auth.uid();
  if v = 500 then raise notice 'T3 PASS: topup credited 500c exactly once';
  else raise exception 'T3 FAIL: balance=% (expected 500)', v; end if;
end $$;

-- ---------- T4: reserve → settle → real cost deducted, hold released ----------
do $$
declare v_avail bigint; v_bal bigint; v_frozen bigint;
begin
  v_avail := public.wallet_reserve('t4_ref', 300);
  if v_avail <> 500 then raise exception 'T4 FAIL: avail=% expected 500', v_avail; end if;
  select balance_cents, frozen_cents into v_bal, v_frozen from public.balances where user_id = auth.uid();
  if v_bal <> 500 or v_frozen <> 300 then raise exception 'T4 FAIL: bal=% frozen=%', v_bal, v_frozen; end if;
  perform public.wallet_settle('t4_ref', 120);
  select balance_cents, frozen_cents into v_bal, v_frozen from public.balances where user_id = auth.uid();
  if v_bal = 380 and v_frozen = 0 then raise notice 'T4 PASS: settled 120c, hold 300c released, balance 380c';
  else raise exception 'T4 FAIL: bal=% frozen=%', v_bal, v_frozen; end if;
end $$;

-- ---------- T5: double settle is idempotent (no double charge) ----------
do $$
declare v_bal bigint;
begin
  perform public.wallet_settle('t4_ref', 120); -- replay
  perform public.wallet_settle('t4_ref', 120); -- replay again
  select balance_cents into v_bal from public.balances where user_id = auth.uid();
  if v_bal = 380 then raise notice 'T5 PASS: repeated settle is a no-op (balance still 380c)';
  else raise exception 'T5 FAIL: balance=% expected 380', v_bal; end if;
end $$;

-- ---------- T6: release returns unused hold (task cancel/fail) ----------
do $$
declare v_frozen bigint;
begin
  perform public.wallet_reserve('t6_ref', 100);
  perform public.wallet_release('t6_ref');
  perform public.wallet_release('t6_ref'); -- idempotent
  select frozen_cents into v_frozen from public.balances where user_id = auth.uid();
  if v_frozen = 0 then raise notice 'T6 PASS: hold released, frozen=0';
  else raise exception 'T6 FAIL: frozen=%', v_frozen; end if;
end $$;

-- ---------- T7: insufficient balance blocks reserve (zero-advance #2) ----------
do $$ begin
  begin
    perform public.wallet_reserve('t7_ref', 999999);
    raise exception 'T7 FAIL: over-balance reserve succeeded';
  exception when sqlstate 'P0001' then
    if sqlerrm like '%WALLET_INSUFFICIENT%' then raise notice 'T7 PASS: WALLET_INSUFFICIENT';
    else raise exception 'T7 FAIL: %', sqlerrm; end if;
  end;
end $$;

-- ---------- T8: RLS isolation — user B cannot see user A wallet data ----------
select set_config('app.user_id','22222222-2222-2222-2222-222222222222', true);
do $$
declare n int;
begin
  select count(*) into n from public.wallet_reservations where user_id <> auth.uid();
  if n = 0 then raise notice 'T8 PASS: wallet_reservations cross-user rows invisible';
  else raise exception 'T8 FAIL: saw % foreign rows', n; end if;
  select count(*) into n from public.topup_orders where user_id <> auth.uid();
  if n = 0 then raise notice 'T8 PASS: topup_orders cross-user rows invisible';
  else raise exception 'T8 FAIL: saw % foreign rows', n; end if;
end $$;

-- ---------- T9: margin math (gross margin, not markup) ----------
-- revenue 500c, model cost $1.00 → margin = (5.00-1.00)/5.00 = 0.80
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', true);
insert into public.commercial_transactions(user_id, order_no, feature, revenue_cents, model_cost_usd)
values ('11111111-1111-1111-1111-111111111111','ord_t9','upscale',500,1.00);
do $$
declare m numeric;
begin
  select margin_pct into m from public.commercial_transactions where order_no='ord_t9';
  if abs(m - 0.80) < 0.0001 then raise notice 'T9 PASS: margin=0.80 ((5.00-1.00)/5.00, gross margin not markup)';
  else raise exception 'T9 FAIL: margin=%', m; end if;
end $$;

-- ---------- T10: price_config — unknown-cost services disabled by default ----------
do $$
declare n int;
begin
  select count(*) into n from public.price_config where enabled = true and est_cost_usd = 0
    and feature in ('upscale','drama_episode');
  if n = 0 then raise notice 'T10 PASS: unknown-cost paid services stay disabled';
  else raise exception 'T10 FAIL: % unknown-cost services enabled', n; end if;
end $$;

-- ---------- T11: entitlement reflects license + balance ----------
-- license registration is service-role only (license-verify Edge Function);
-- a user self-insert is blocked by RLS (see test_admin_rls.sql A2)
set role service_role;
select set_config('app.user_id','', false);
insert into public.licenses(user_id, license_key_hash)
values ('11111111-1111-1111-1111-111111111111', repeat('a',64));
set role authenticated;
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
do $$
declare e json;
begin
  select get_entitlement() into e;
  if (e->>'license')::boolean and (e->'balance'->>'balance_cents')::bigint = 380 then
    raise notice 'T11 PASS: entitlement license=true balance=380c';
  else raise exception 'T11 FAIL: %', e; end if;
end $$;

do $$ begin raise notice 'ALL COMMERCIAL-V1 SQL TESTS COMPLETED (11/11 PASS)'; end $$;
