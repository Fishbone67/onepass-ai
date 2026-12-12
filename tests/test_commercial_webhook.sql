-- ============================================================
-- OnePass commercial-v1 — webhook layer tests (local PG16).
-- Run AFTER: setup_auth.sql, schema.sql, migrations (agent-workspace,
-- center-tasks, budget-reservations, settlement-rpc, commercial-v1,
-- commercial-v1-webhook), then test_commercial_v1.sql.
-- Covers task-book A6: provider idempotency, seller/product
-- verification, refund path, zero-advance (no ping → no credit).
-- Run as: psql -v ON_ERROR_STOP=1 -f this
-- ============================================================
delete from public.webhook_events where event_id like 'evt_t%';
delete from public.commercial_transactions where order_no like 'ord_t%';
delete from public.topup_orders where order_no like 'ord_t%';
delete from public.balance_transactions where ref_id like 'ord_t%' or ref_id like 'evt_t%';
delete from public.balances where user_id in
  ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');

-- ---------- W1: ping with wrong seller is rejected, nothing credited ----------
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('11111111-1111-1111-1111-111111111111','ord_t_w1','topup_10',1000);
select set_config('app.user_id','', false); -- service-role-like context (owner)
do $$ declare r json; begin
  r := public.gumroad_ping_process('evt_t_w1','sale','BAD_SELLER','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w1','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==');
  if r->>'accepted' = 'false' and r->>'reason' = 'SELLER_MISMATCH' then raise notice 'W1 PASS: seller mismatch rejected';
  else raise exception 'W1 FAIL: %', r; end if;
end $$;
set role authenticated;
do $$ begin
  perform public.topup_confirm('ord_t_w1','evt_t_w1');
  raise exception 'W1b FAIL: browser-context confirm should be revoked';
exception when insufficient_privilege then raise notice 'W1b PASS: topup_confirm not callable outside service role';
end $$;
reset role;

-- ---------- W2: valid sale ping credits exactly once; replay is a no-op ----------
select public.gumroad_ping_process('evt_t_w2','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
  'a@test.local','ord_t_w1','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==');
do $$ declare v bigint; r json; begin
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v = 1000 then raise notice 'W2 PASS: sale credited 1000c'; else raise exception 'W2 FAIL: balance=%', v; end if;
  r := public.gumroad_ping_process('evt_t_w2','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w1','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==');
  if r->>'reason' = 'DUPLICATE_EVENT' then raise notice 'W2b PASS: replay deduped'; else raise exception 'W2b FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v = 1000 then raise notice 'W2c PASS: replay credited nothing'; else raise exception 'W2c FAIL: balance=%', v; end if;
end $$;

-- ---------- W3: refund ping claws back the credited amount ----------
select public.gumroad_ping_process('evt_t_w3','refund','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
  'a@test.local','ord_t_w1','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==');
do $$ declare v bigint; s text; begin
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v = 0 then raise notice 'W3 PASS: refund clawed back to 0c'; else raise exception 'W3 FAIL: balance=%', v; end if;
  select status into s from public.topup_orders where order_no='ord_t_w1';
  if s = 'refunded' then raise notice 'W3b PASS: order marked refunded'; else raise exception 'W3b FAIL: status=%', s; end if;
end $$;

-- ---------- W4: refund on zero balance cannot go negative ----------
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('22222222-2222-2222-2222-222222222222','ord_t_w4','topup_5',500);
-- simulate: order paid but balance already spent (edge case) → claw-back guard skips
update public.topup_orders set status='paid', provider_ref='evt_t_w4x', paid_at=now() where order_no='ord_t_w4';
delete from public.balances where user_id='22222222-2222-2222-2222-222222222222';
insert into public.balances(user_id, balance_cents) values ('22222222-2222-2222-2222-222222222222', 0);
select public.gumroad_ping_process('evt_t_w4','refund','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
  'b@test.local','ord_t_w4','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==');
do $$ declare v bigint; begin
  select balance_cents into v from public.balances where user_id='22222222-2222-2222-2222-222222222222';
  if v = 0 then raise notice 'W4 PASS: balance never negative'; else raise exception 'W4 FAIL: balance=%', v; end if;
end $$;

-- ---------- W5: ping without order_no is accepted but credits nothing ----------
select public.gumroad_ping_process('evt_t_w5','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
  'a@test.local',null,'{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==');
do $$ declare r int; begin
  select count(*) into r from public.balance_transactions where ref_id='evt_t_w5';
  if r = 0 then raise notice 'W5 PASS: sale without order credited nothing'; else raise exception 'W5 FAIL'; end if;
end $$;

-- ---------- W6: RLS — webhook_events invisible to authenticated users ----------
set role authenticated;
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
do $$ declare r int; begin
  select count(*) into r from public.webhook_events;
  if r = 0 then raise notice 'W6 PASS: webhook_events hidden from users'; else raise exception 'W6 FAIL: saw % rows', r; end if;
exception when insufficient_privilege then raise notice 'W6 PASS: webhook_events not readable (revoked)';
end $$;
reset role;

-- ---------- W7: amount mismatch is rejected, nothing credited ----------
delete from public.webhook_events where event_id like 'evt_t%';
delete from public.commercial_transactions where order_no like 'ord_t%';
delete from public.topup_orders where order_no like 'ord_t%';
delete from public.balance_transactions where ref_id like 'ord_t%' or ref_id like 'evt_t%';
delete from public.balances where user_id in
  ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('11111111-1111-1111-1111-111111111111','ord_t_w7','topup_10',1000);
do $$ declare r json; v bigint; begin
  r := public.gumroad_ping_process('evt_t_w7','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w7','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 999, null, false);
  if r->>'accepted' = 'false' and r->>'reason' = 'AMOUNT_MISMATCH' then
    raise notice 'W7 PASS: amount mismatch rejected';
  else raise exception 'W7 FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v is null or v = 0 then raise notice 'W7b PASS: nothing credited on mismatch'; else raise exception 'W7b FAIL: balance=%', v; end if;
end $$;

-- ---------- W7c: correct amount then credits ----------
do $$ declare r json; v bigint; begin
  r := public.gumroad_ping_process('evt_t_w7c','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w7','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 1000, 'USD', false);
  if r->>'reason' = 'TOPUP_CONFIRMED' then raise notice 'W7c PASS: correct amount credited'; else raise exception 'W7c FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v = 1000 then raise notice 'W7d PASS: balance=1000c'; else raise exception 'W7d FAIL: balance=%', v; end if;
end $$;

-- ---------- W8: non-USD currency rejected ----------
do $$ declare r json; begin
  r := public.gumroad_ping_process('evt_t_w8','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w7','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 1000, 'EUR', false);
  if r->>'accepted' = 'false' and r->>'reason' = 'CURRENCY_MISMATCH' then
    raise notice 'W8 PASS: non-USD rejected';
  else raise exception 'W8 FAIL: %', r; end if;
end $$;

-- ---------- W9: Gumroad test ping (test=true) records but never credits ----------
delete from public.topup_orders where order_no='ord_t_w9';
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('11111111-1111-1111-1111-111111111111','ord_t_w9','topup_5',500);
do $$ declare r json; v bigint; begin
  r := public.gumroad_ping_process('evt_t_w9','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w9','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 500, null, true);
  if r->>'reason' = 'TEST_PING_NO_CREDIT' then raise notice 'W9 PASS: test ping not credited'; else raise exception 'W9 FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v = 1000 then raise notice 'W9b PASS: balance unchanged after test ping'; else raise exception 'W9b FAIL: balance=%', v; end if;
end $$;

-- ---------- W10: refund ping carries the SAME sale_id as the sale ----------
-- (Gumroad refund events reuse sale_id; dedup key is (event_id,event_type))
do $$ declare r json; v bigint; s text; begin
  r := public.gumroad_ping_process('evt_t_w7c','refund','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'a@test.local','ord_t_w7','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', null, null, false);
  if r->>'reason' = 'REFUND_PROCESSED' then raise notice 'W10 PASS: refund with same sale_id processed'; else raise exception 'W10 FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='11111111-1111-1111-1111-111111111111';
  if v = 0 then raise notice 'W10b PASS: clawed back to 0c'; else raise exception 'W10b FAIL: balance=%', v; end if;
  select status into s from public.topup_orders where order_no='ord_t_w7';
  if s = 'refunded' then raise notice 'W10c PASS: order refunded'; else raise exception 'W10c FAIL: status=%', s; end if;
end $$;

-- ---------- W11: refund BEFORE sale — later sale ping must not credit ----------
delete from public.topup_orders where order_no='ord_t_w11';
delete from public.webhook_events where event_id='evt_t_w11';
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('22222222-2222-2222-2222-222222222222','ord_t_w11','topup_10',1000);
do $$ declare r json; v bigint; s text; begin
  -- refund arrives first (ordering not guaranteed)
  r := public.gumroad_ping_process('evt_t_w11','refund','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'b@test.local','ord_t_w11','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', null, null, false);
  if r->>'reason' = 'REFUND_BEFORE_SALE_BLOCKED' then raise notice 'W11 PASS: early refund recorded'; else raise exception 'W11 FAIL: %', r; end if;
  -- sale ping arrives late
  r := public.gumroad_ping_process('evt_t_w11','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'b@test.local','ord_t_w11','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 1000, null, false);
  if r->>'reason' = 'REFUND_ALREADY_SEEN' then raise notice 'W11b PASS: late sale ping refused to credit'; else raise exception 'W11b FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='22222222-2222-2222-2222-222222222222';
  if v is null or v = 0 then raise notice 'W11c PASS: refunded buyer credited nothing'; else raise exception 'W11c FAIL: balance=%', v; end if;
  select status into s from public.topup_orders where order_no='ord_t_w11';
  if s = 'refunded' then raise notice 'W11d PASS: order stays refunded'; else raise exception 'W11d FAIL: status=%', s; end if;
end $$;

-- ---------- W12: duplicate callback returns DUPLICATE_EVENT, no double credit ----------
delete from public.topup_orders where order_no='ord_t_w12';
delete from public.webhook_events where event_id='evt_t_w12';
insert into public.topup_orders(user_id, order_no, sku, amount_cents)
values ('22222222-2222-2222-2222-222222222222','ord_t_w12','topup_5',500);
do $$ declare r json; v bigint; begin
  perform public.gumroad_ping_process('evt_t_w12','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'b@test.local','ord_t_w12','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 500, null, false);
  r := public.gumroad_ping_process('evt_t_w12','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'b@test.local','ord_t_w12','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 500, null, false);
  if r->>'reason' = 'DUPLICATE_EVENT' then raise notice 'W12 PASS: duplicate callback deduped'; else raise exception 'W12 FAIL: %', r; end if;
  select balance_cents into v from public.balances where user_id='22222222-2222-2222-2222-222222222222';
  if v = 500 then raise notice 'W12b PASS: credited exactly once'; else raise exception 'W12b FAIL: balance=%', v; end if;
end $$;

-- ---------- W13: order not found — recorded, nothing credited ----------
do $$ declare r json; begin
  r := public.gumroad_ping_process('evt_t_w13','sale','SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==',
    'b@test.local','ord_t_nope','{}'::jsonb,'SELLER_OK','yxNZ7rlBB3_iWcO-FJaFpA==', 500, null, false);
  if r->>'reason' = 'ORDER_NOT_FOUND' then raise notice 'W13 PASS: unknown order not credited'; else raise exception 'W13 FAIL: %', r; end if;
end $$;
