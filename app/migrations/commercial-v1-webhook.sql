-- ============================================================
-- OnePass Commercial v1 — payment webhook layer (task-book A6).
--
-- DEPENDS ON: commercial-v1.sql (topup_orders, topup_confirm,
-- licenses, price_config).
--
-- DESIGN (static-site reality):
--   The site is GitHub Pages; the only server is Supabase. Payment
--   callbacks therefore land on a Supabase Edge Function
--   (supabase/functions/gumroad-ping, code in this repo, deployment
--   gated on boss approval — task-book part 14). The edge function:
--     1. checks the shared webhook secret (env GUMROAD_PING_SECRET),
--     2. verifies seller_id / product_id against env values,
--     3. records the raw ping in webhook_events (unique event id →
--        provider-level idempotency, replay = no-op),
--     4. calls topup_confirm() with the service role (wallet credited
--        exactly once) or marks refunded.
--   The browser can do none of this: webhook_events has no anon/
--   authenticated policies at all, and topup_confirm stays
--   service-role-only (already revoked in commercial-v1.sql).
--
-- ZERO-ADVANCE: a ping that fails verification never credits
-- anything; an order without a verified ping stays PENDING forever.
-- ============================================================

-- ---------- 1. webhook_events (raw ping log + provider idempotency) ----------
create table if not exists public.webhook_events (
  id             uuid primary key default gen_random_uuid(),
  provider       text not null default 'gumroad',
  event_id       text not null,                -- Gumroad sale_id / provider event id
  event_type     text not null default 'sale'
                 check (event_type in ('sale','refund','dispute','unknown')),
  order_no       text,                         -- matched topup order (custom field), if any
  seller_id      text,
  product_id     text,
  email          text,                         -- buyer email from ping (PII: minimal, hashed at query time)
  payload        jsonb not null default '{}'::jsonb,
  accepted       boolean not null default false,
  reject_reason  text,
  processed_at   timestamptz,
  created_at     timestamptz not null default now(),
  unique (provider, event_id)                  -- replay protection at the row level
);
-- no RLS policies: reachable only via service role (edge function).
alter table public.webhook_events enable row level security;
revoke all on public.webhook_events from anon, authenticated;

-- ---------- 2. gumroad_ping_process (service-role only) ----------
-- Verifies seller/product, dedups, confirms the topup or marks refund.
-- Returns json: {accepted: bool, reason: text}.
create or replace function public.gumroad_ping_process(
  p_event_id    text,
  p_event_type  text,
  p_seller_id   text,
  p_product_id  text,
  p_email       text,
  p_order_no    text,
  p_payload      jsonb,
  p_expected_seller  text default null,
  p_expected_product text default null
)
returns json
language plpgsql security definer set search_path = public as $$
declare
  v_order   public.topup_orders;
  v_reject  text := null;
begin
  -- 1. environment verification (edge function passes env values in)
  if p_expected_seller is not null and p_seller_id is distinct from p_expected_seller then
    v_reject := 'SELLER_MISMATCH';
  elsif p_expected_product is not null and p_product_id is distinct from p_expected_product then
    v_reject := 'PRODUCT_MISMATCH';
  elsif p_event_id is null or p_event_id = '' then
    v_reject := 'MISSING_EVENT_ID';
  end if;

  -- 2. record the ping (unique(provider,event_id) → replay lands here as dup)
  begin
    insert into public.webhook_events
      (event_id, event_type, order_no, seller_id, product_id, email, payload, accepted, reject_reason, processed_at)
    values
      (p_event_id, coalesce(p_event_type,'unknown'), p_order_no, p_seller_id, p_product_id,
       p_email, coalesce(p_payload,'{}'::jsonb), v_reject is null, v_reject,
       case when v_reject is null then now() end);
  exception when unique_violation then
    return json_build_object('accepted', false, 'reason', 'DUPLICATE_EVENT');
  end;

  if v_reject is not null then
    return json_build_object('accepted', false, 'reason', v_reject);
  end if;

  -- 3. act on the event
  if p_event_type = 'refund' then
    if p_order_no is null then
      return json_build_object('accepted', true, 'reason', 'REFUND_NO_ORDER');
    end if;
    update public.topup_orders
      set status = 'refunded'
      where order_no = p_order_no and status = 'paid';
    if found then
      -- claw back the credited amount (balance cannot go negative by construction:
      -- only refund what was actually credited for this order)
      update public.balances b
        set balance_cents = b.balance_cents - t.amount_cents, updated_at = now()
        from public.topup_orders t
        where t.order_no = p_order_no and b.user_id = t.user_id
          and b.balance_cents >= t.amount_cents;
      insert into public.balance_transactions(user_id, kind, amount_cents, balance_after, ref_id, note)
      select t.user_id, 'refund', -t.amount_cents, b.balance_cents, t.order_no, 'gumroad refund ping'
        from public.topup_orders t join public.balances b on b.user_id = t.user_id
        where t.order_no = p_order_no;
    end if;
    return json_build_object('accepted', true, 'reason', 'REFUND_PROCESSED');
  end if;

  -- sale: match the order
  if p_order_no is null then
    return json_build_object('accepted', true, 'reason', 'SALE_NO_ORDER');
  end if;
  select * into v_order from public.topup_orders where order_no = p_order_no;
  if v_order.id is null then
    return json_build_object('accepted', true, 'reason', 'ORDER_NOT_FOUND');
  end if;
  perform public.topup_confirm(p_order_no, p_event_id);
  return json_build_object('accepted', true, 'reason', 'TOPUP_CONFIRMED');
end;
$$;
revoke execute on function public.gumroad_ping_process(text,text,text,text,text,text,jsonb,text,text) from anon, authenticated;
revoke execute on function public.gumroad_ping_process(text,text,text,text,text,text,jsonb,text,text) from public;
grant execute on function public.gumroad_ping_process(text,text,text,text,text,text,jsonb,text,text) to service_role;
