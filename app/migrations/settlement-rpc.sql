-- ============================================================
-- P0-1 round 3 (GPT review): unified settlement transaction +
-- hardened reservation security.
--
-- WHAT THIS ADDS
--   1. Historical req_id dedup: before the unique index can be trusted,
--      duplicate usage_records rows (same req_id) are collapsed, keeping
--      the EARLIEST row per req_id. Idempotent — safe to re-run.
--   2. settle_usage(): ONE database transaction that does
--        - actual consumption entry (usage_records insert, exactly once
--          per req_id — a repeated callback is a no-op, never double billed)
--        - reservation status update (settled when cost > 0, released when 0)
--        - release amount record (settled_cost_usd on the reservation;
--          center_tasks.released_usd = reserved_usd - spent_usd client-side)
--        - overage recording (actual cost above the reserved amount is
--          returned to the caller and fully billed — never silently capped)
--      Consumption entry and reservation release are no longer two
--      independent writes: they commit together or not at all. A failed
--      call leaves the reservation 'reserved' (cap stays held) and the
--      client retry queue re-runs the SAME req_id — idempotent, so a retry
--      can never double charge.
--   3. Security hardening: reserve_budget / finalize_reservation /
--      settle_usage become SECURITY DEFINER with a pinned search_path, and
--      DIRECT insert/update/delete on budget_reservations is revoked from
--      anon+authenticated. Ordinary clients can no longer tamper with
--      reservation amounts or settlement status — the only path is the RPC,
--      which enforces the cap atomically. RLS stays enabled as defense in
--      depth (the definer functions verify auth.uid() internally).
--      usage_records keeps its own-row RLS policies; clients may still
--      insert their own rows directly (dashboard reads them), but the
--      unified path is settle_usage.
--
-- RELATIONSHIP TO agent_tasks (unchanged): agent_tasks keeps its own
-- user-entered per-task budget and agent_runs history. The monthly cloud
-- pool (user_budgets + budget_reservations + usage_records) is shared by
-- ALL centers — including agents.html, which now reserves per model call
-- from the same pool. No column or policy on agent_tasks is touched.
--
-- Safe to re-run: IF NOT EXISTS / CREATE OR REPLACE / ON CONFLICT.
-- ============================================================

-- ---------- 1. historical req_id dedup (keep earliest row) ----------
-- The unique index idx_usage_req_id_unique (round 2) fails loudly if
-- historical duplicates exist. This dedup runs first so the migration is
-- applicable to databases that accumulated duplicates before the index.
delete from public.usage_records a
using public.usage_records b
where a.req_id is not null
  and a.req_id = b.req_id
  and (a.created_at, a.id) > (b.created_at, b.id);

-- ---------- 2. unified settlement transaction ----------
-- p_req_id    unique per real API call (exactly-once consumption entry;
--             null = reservation-only close, no usage row)
-- p_client_ref reservation to close in the same transaction (null = usage-only)
-- p_status    'done' | 'failed' (failed rows carry cost 0)
-- Returns json {duplicate, overage}:
--   duplicate true  → this req_id was already settled (no second row)
--   overage    > 0 → actual cost exceeded the reserved amount; the full
--                     cost is billed and the difference is reported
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
begin
  if v_user is null then
    raise exception 'NOT_AUTHENTICATED';
  end if;
  if p_req_id is null and p_client_ref is null then
    raise exception 'SETTLE_TARGET_REQUIRED';
  end if;

  -- exactly-once consumption entry (row-locked by the unique index)
  if p_req_id is not null then
    select * into v_existing from public.usage_records
      where req_id = p_req_id limit 1;
    if v_existing.id is null then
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
         p_req_id);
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

-- ---------- 3. security hardening ----------
-- Reserve/finalize become SECURITY DEFINER (they verify auth.uid()
-- internally); direct DML on budget_reservations is revoked so ordinary
-- clients cannot create, inflate or close reservations outside the
-- atomic cap check.
create or replace function public.reserve_budget(p_client_ref text, p_amount numeric)
returns numeric
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user     uuid := auth.uid();
  v_budget   numeric(12,4);
  v_spent    numeric(12,6);
  v_reserved numeric(12,6);
  v_existing public.budget_reservations;
begin
  if v_user is null then
    raise exception 'NOT_AUTHENTICATED';
  end if;
  -- idempotent: the same client_ref always returns the same answer
  select * into v_existing from public.budget_reservations
    where user_id = v_user and client_ref = p_client_ref;
  insert into public.user_budgets(user_id) values (v_user)
    on conflict (user_id) do nothing;
  select monthly_budget_usd into v_budget
    from public.user_budgets where user_id = v_user for update;
  if v_budget is null or v_budget <= 0 then
    return null; -- no budget configured → no enforcement
  end if;
  select coalesce(sum(cost_usd), 0) into v_spent
    from public.usage_records
    where user_id = v_user and created_at >= date_trunc('month', now());
  select coalesce(sum(amount_usd), 0) into v_reserved
    from public.budget_reservations
    where user_id = v_user and status = 'reserved';
  if v_existing.id is not null then
    return coalesce(v_existing.remaining_before, v_budget - v_spent - v_reserved);
  end if;
  if (v_budget - v_spent - v_reserved) <= 0
     or (v_spent + v_reserved + p_amount) > v_budget then
    raise exception 'BUDGET_EXCEEDED';
  end if;
  insert into public.budget_reservations
    (user_id, client_ref, amount_usd, status, remaining_before)
  values
    (v_user, p_client_ref, p_amount, 'reserved', v_budget - v_spent - v_reserved);
  return v_budget - v_spent - v_reserved;
end;
$$;

create or replace function public.finalize_reservation(p_client_ref text, p_cost numeric)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_user uuid := auth.uid();
begin
  if v_user is null then
    raise exception 'NOT_AUTHENTICATED';
  end if;
  update public.budget_reservations
    set status = (case when coalesce(p_cost, 0) > 0 then 'settled' else 'released' end),
        settled_cost_usd = coalesce(p_cost, 0),
        updated_at = now()
    where user_id = v_user and client_ref = p_client_ref and status = 'reserved';
end;
$$;

-- clients may read their own reservations (transparency) but never write
revoke insert, update, delete on public.budget_reservations from anon, authenticated;

-- ---------- grants (RLS still restricts rows) ----------
grant execute on function public.settle_usage(text, text, text, text, bigint, bigint, numeric, text, text),
  public.reserve_budget(text, numeric), public.finalize_reservation(text, numeric),
  public.budget_snapshot() to anon, authenticated;
