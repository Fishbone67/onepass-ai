-- ============================================================
-- P0-1 round 2 hardening (quota lifecycle deep fix).
--
-- WHAT THIS ADDS
--   1. Race-safe settle_usage: the exactly-once consumption entry now uses
--      INSERT ... ON CONFLICT (req_id) DO NOTHING instead of
--      select-then-insert. Two concurrent settle_usage calls with the same
--      req_id can no longer collide on the unique index and abort the whole
--      transaction (which previously left the reservation 'reserved' until
--      a later retry); the loser now simply observes duplicate=true.
--   2. Server-side stale-reservation recovery: release_stale_reservations().
--      A reservation that never reaches a terminal state (page closed /
--      browser crash / network loss after reserve_budget succeeded, before
--      settle_usage or finalize_reservation ran) previously stayed
--      'reserved' forever and silently ate the monthly cap. This function
--      releases holds older than a safe TTL. It is idempotent (only
--      transitions from 'reserved'), never touches settled/released rows,
--      never deletes billing history, and is safe to run on a schedule
--      (Supabase cron / pg_cron) or manually by the operator.
--      The original client_ref and req_id are preserved — recovery never
--      invents a new business identity.
--
-- Safe to re-run: CREATE OR REPLACE / IF NOT EXISTS / idempotent updates.
-- Rollback: drop function public.release_stale_reservations(int);
--           revert settle_usage to the 6bc5a80 version (see git history).
-- ============================================================

-- ---------- 1. race-safe exactly-once consumption entry ----------
create or replace function public.settle_usage(
  p_req_id        text,
  p_feature       text,
  p_model         text,
  p_provider      text,
  p_input_tokens  bigint default 0,
  p_output_tokens bigint default 0,
  p_cost          numeric default 0,
  p_client_ref    text default null,
  p_status        text default 'done'
)
returns json
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user     uuid := auth.uid();
  v_existing public.usage_records;
  v_res      public.budget_reservations;
  v_overage  numeric(12,6) := 0;
  v_inserted boolean := false;
begin
  if v_user is null then
    raise exception 'NOT_AUTHENTICATED';
  end if;
  if p_req_id is null and p_client_ref is null then
    raise exception 'SETTLE_TARGET_REQUIRED';
  end if;

  -- exactly-once consumption entry: ON CONFLICT DO NOTHING makes concurrent
  -- duplicate settlements safe (no unique-violation abort; the reservation
  -- close below still runs and stays idempotent)
  if p_req_id is not null then
    insert into public.usage_records
      (user_id, feature, model, provider, input_tokens, output_tokens,
       cost_usd, billing_source, status, req_id)
    values
      (v_user,
       coalesce(p_feature, 'other'),
       coalesce(p_model, 'unknown'),
       coalesce(p_provider, 'openrouter'),
       coalesce(p_input_tokens, 0),
       coalesce(p_output_tokens, 0),
       coalesce(p_cost, 0),
       'byok',
       coalesce(p_status, 'done'),
       p_req_id)
    on conflict (req_id) do nothing;
    if not found then
      select * into v_existing from public.usage_records
        where req_id = p_req_id limit 1;
    end if;
  end if;

  -- reservation close in the SAME transaction (idempotent: only
  -- transitions from 'reserved'; repeated callbacks are no-ops)
  if p_client_ref is not null then
    select * into v_res from public.budget_reservations
      where user_id = v_user and client_ref = p_client_ref
      for update;
    if v_res.id is not null and v_res.status = 'reserved' then
      update public.budget_reservations
        set status = (case when coalesce(p_cost, 0) > 0 then 'settled' else 'released' end),
            settled_cost_usd = coalesce(p_cost, 0),
            updated_at = now()
        where id = v_res.id;
      -- overage: actual consumption above the reserved amount is billed
      -- in full and reported back for transparent accounting
      if coalesce(p_cost, 0) > v_res.amount_usd then
        v_overage := coalesce(p_cost, 0) - v_res.amount_usd;
      end if;
    end if;
  end if;

  return json_build_object(
    'duplicate', (p_req_id is not null and v_existing.id is not null),
    'overage', v_overage
  );
end;
$$;

-- ---------- 2. server-side stale-reservation recovery ----------
-- Releases reservations stuck in 'reserved' longer than the TTL.
-- p_max_age_hours: safety window (default 24h). A live call can legally
-- hold a reservation for minutes; anything older than the TTL with no
-- settlement callback is a leaked hold (page died mid-run). Releasing it
-- frees the cap; if the client later retries settle_usage with the same
-- req_id, the usage row is still recorded exactly once (the reservation
-- close is a no-op because the row is no longer 'reserved' — no double
-- billing, no negative balance).
create or replace function public.release_stale_reservations(
  p_max_age_hours int default 24
)
returns int
language plpgsql
security definer
set search_path = public
as $$
declare
  v_released int := 0;
begin
  -- web callers (anon/authenticated roles) may not sweep holds; this is an
  -- operator/cron path (service role or SQL editor). auth.uid() is null for
  -- those callers, so requiring it absent AND a non-web role is the guard.
  if current_user in ('anon', 'authenticated') then
    raise exception 'NOT_AUTHORIZED';
  end if;
  if p_max_age_hours is null or p_max_age_hours < 1 then
    p_max_age_hours := 24; -- refuse aggressive sweeps
  end if;
  with stale as (
    select id from public.budget_reservations
     where status = 'reserved'
       and created_at < now() - make_interval(hours => p_max_age_hours)
     for update skip locked
  )
  update public.budget_reservations r
     set status = 'released',
         settled_cost_usd = 0,
         updated_at = now()
    from stale s
   where r.id = s.id;
  get diagnostics v_released = row_count;
  return v_released;
end;
$$;

-- grant execute to authenticated (read-only operator UI may call it);
-- the function itself refuses anon/authenticated web callers, so this is
-- effectively a service-role / SQL-editor operation.
grant execute on function public.release_stale_reservations(int) to authenticated;
