-- ============================================================
-- OnePass admin-v1 + RLS privilege-escalation tests (local PG16).
-- Simulates Supabase auth.uid() via current_setting('app.user_id').
-- Covers:
--   A1 user cannot self-insert a subscription (period_end=2099 fix)
--   A2 user cannot self-insert a license (fake 64-hex digest fix)
--   A3 user cannot forge a topup SKU/amount pair (CHECK constraint)
--   A4 non-admin cannot read other users' refund requests
--   A5 non-admin cannot call admin_decide_refund
--   A6 admin (allowlisted) reads all refund requests via RLS
--   A7 admin decides a refund via the RPC; history is appended
--   A8 non-admin cannot read admin_users (allowlist probing blocked)
-- Run: psql -v ON_ERROR_STOP=1 -f this (after migrations)
-- ============================================================
create or replace function auth.uid() returns uuid language sql stable as $$
  select nullif(current_setting('app.user_id', true), '')::uuid
$$;

-- local auth.users stub: add the columns Supabase's real table has, so the
-- handle_new_user trigger (profiles/balances auto-create) works for new users
alter table auth.users add column if not exists phone text;
alter table auth.users add column if not exists raw_user_meta_data jsonb;

-- three test users: two regular, one admin
insert into auth.users(id, email) values
  ('11111111-1111-1111-1111-111111111111','a@test.local'),
  ('22222222-2222-2222-2222-222222222222','b@test.local'),
  ('33333333-3333-3333-3333-333333333333','admin@test.local')
on conflict do nothing;

-- cleanup from any previous run (service-role context, RLS bypassed by owner)
delete from public.refund_requests where user_id in
  ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');
delete from public.licenses where license_key_hash = repeat('a',64);
delete from public.subscriptions where user_id in
  ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');
delete from public.topup_orders where order_no like 'ord_a%';
delete from public.admin_users where user_id = '33333333-3333-3333-3333-333333333333';

-- ---------- A1: user cannot self-insert a subscription ----------
set role authenticated;
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
do $$ begin
  begin
    insert into public.subscriptions(user_id, plan, period_end)
    values ('11111111-1111-1111-1111-111111111111','yearly','2099-01-01'::timestamptz);
    raise exception 'A1 FAIL: user self-inserted a subscription';
  exception when insufficient_privilege then raise notice 'A1 PASS: no insert grant/policy on subscriptions';
  when sqlstate '42501' then raise notice 'A1 PASS: subscription self-insert blocked by RLS';
  end;
end $$;

-- ---------- A2: user cannot self-insert a license ----------
do $$ begin
  begin
    insert into public.licenses(user_id, license_key_hash)
    values ('11111111-1111-1111-1111-111111111111', repeat('a',64));
    raise exception 'A2 FAIL: user self-inserted a license';
  exception when insufficient_privilege then raise notice 'A2 PASS: no insert grant/policy on licenses';
  when sqlstate '42501' then raise notice 'A2 PASS: license self-insert blocked by RLS';
  end;
end $$;

-- ---------- A3: user cannot forge a topup SKU/amount pair ----------
do $$ begin
  begin
    insert into public.topup_orders(user_id, order_no, sku, amount_cents)
    values ('11111111-1111-1111-1111-111111111111','ord_a3','topup_5',1);
    raise exception 'A3 FAIL: user forged topup_5 for 1 cent';
  exception when check_violation then raise notice 'A3 PASS: topup_sku_amount CHECK rejected forged amount';
  when insufficient_privilege then raise notice 'A3 PASS: insert not permitted';
  when sqlstate '42501' then raise notice 'A3 PASS: insert blocked';
  end;
end $$;

-- ---------- A4: user cannot read other users' refund requests ----------
-- user A files a refund request (own insert allowed)
insert into public.refund_requests(user_id, payment_ref, amount_cents, reason_code, user_note)
values ('11111111-1111-1111-1111-111111111111','ord_a4',1000,'duplicate_charge','charged twice');
-- user B files one too
-- (switch identity)
select set_config('app.user_id','22222222-2222-2222-2222-222222222222', false);
insert into public.refund_requests(user_id, payment_ref, amount_cents, reason_code, user_note)
values ('22222222-2222-2222-2222-222222222222','ord_a4b',1000,'other','mine only');
do $$
declare v_count int;
begin
  select count(*) into v_count from public.refund_requests;
  if v_count = 1 then raise notice 'A4 PASS: user sees only own refund request';
  else raise exception 'A4 FAIL: user sees % refund rows (expected 1)', v_count; end if;
end $$;

-- ---------- A5: non-admin cannot call admin_decide_refund ----------
do $$
declare v_id uuid;
begin
  select id into v_id from public.refund_requests where user_id = '22222222-2222-2222-2222-222222222222';
  begin
    perform public.admin_decide_refund(v_id, 'approve', 'nope');
    raise exception 'A5 FAIL: non-admin decided a refund';
  exception
    when sqlstate 'P0001' then
      if sqlerrm like '%FORBIDDEN_NOT_ADMIN%' then raise notice 'A5 PASS: RPC rejected non-admin';
      else raise exception 'A5 FAIL: %', sqlerrm; end if;
    when insufficient_privilege then raise notice 'A5 PASS: RPC not executable for non-admin';
  end;
end $$;

-- ---------- A6/A7: allowlisted admin reads all + decides via RPC ----------
set role service_role;
select set_config('app.user_id','', false);
insert into public.admin_users(user_id) values ('33333333-3333-3333-3333-333333333333');
set role authenticated;
select set_config('app.user_id','33333333-3333-3333-3333-333333333333', false);
do $$
declare v_count int;
begin
  if not public.is_admin() then raise exception 'A6 FAIL: is_admin() false for allowlisted admin'; end if;
  select count(*) into v_count from public.refund_requests;
  if v_count = 2 then raise notice 'A6 PASS: admin reads all refund requests via RLS';
  else raise exception 'A6 FAIL: admin sees % rows (expected 2)', v_count; end if;
end $$;

do $$
declare v_id uuid; v_status text; v_hist jsonb;
begin
  select id into v_id from public.refund_requests
    where user_id = '11111111-1111-1111-1111-111111111111' and status = 'pending';
  perform public.admin_decide_refund(v_id, 'approve', 'verified duplicate charge');
  select status, history into v_status, v_hist from public.refund_requests where id = v_id;
  if v_status = 'approved' and v_hist is not null and jsonb_array_length(v_hist) = 1 then
    raise notice 'A7 PASS: admin RPC decided refund, history appended';
  else raise exception 'A7 FAIL: status=% history=%', v_status, v_hist; end if;
  -- second decision on the same request must fail (already decided)
  begin
    perform public.admin_decide_refund(v_id, 'reject', 'replay');
    raise exception 'A7 FAIL: replay decision accepted';
  exception when sqlstate 'P0001' then
    if sqlerrm like '%REQUEST_NOT_FOUND_OR_ALREADY_DECIDED%' then raise notice 'A7 PASS: replay decision rejected';
    else raise exception 'A7 FAIL: %', sqlerrm; end if;
  end;
end $$;

-- ---------- A8: non-admin cannot read the admin allowlist ----------
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
do $$
declare v_count int;
begin
  select count(*) into v_count from public.admin_users;
  if v_count = 0 then raise notice 'A8 PASS: admin allowlist hidden from regular users';
  else raise exception 'A8 FAIL: user probed % admin rows', v_count; end if;
end $$;

-- ---------- A9: get_entitlement stays false for a user with no payment ----------
do $$
declare e json;
begin
  e := public.get_entitlement();
  if (e->>'license')::boolean = false
     and (e->>'subscription' is null or e->>'subscription' = 'null') then
    raise notice 'A9 PASS: no license/subscription entitlement without payment';
  else raise exception 'A9 FAIL: entitlement leaked: %', e; end if;
end $$;

reset role;
