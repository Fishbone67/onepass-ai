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
