-- ============================================================
-- P0-1 round 2 (GPT review): cloud-authoritative budget ledger
-- + atomic task-level reservations.
--
-- FOUR DISTINCT CONCEPTS — never conflate them:
--   budget cap     user_budgets.monthly_budget_usd
--                  (NULL/absent row = user set no budget → no enforcement;
--                  local op_budget is only the offline fallback/cache)
--   reservation    budget_reservations row with status 'reserved',
--                  created atomically by reserve_budget() inside one
--                  transaction guarded by a row lock on user_budgets —
--                  concurrent tasks can never both pass the cap check
--   actual spend   usage_records.cost_usd, settled exactly once per call
--                  (unique req_id below)
--   release        budget_reservations.status 'released' (closed with no
--                  consumption) or 'settled' (closed with the actual cost);
--                  center_tasks.released_usd = reserved_usd - spent_usd
--
-- remaining = cap - month spent - active reservations.
--
-- center_tasks.budget_usd is a SNAPSHOT of the remaining allowance at task
-- start. The column existing does NOT mean a reservation was made — the
-- reservation is its own row in budget_reservations, referenced by
-- client_ref (the browser local_id).
--
-- Relationship to agent_tasks (unchanged): agent_tasks keeps its own
-- user-entered budget and per-call reserve/settle/release via agent_runs.
-- Both layers draw from the same monthly pool conceptually; this migration
-- adds no column and no policy to agent_tasks. RLS is untouched.
--
-- Safe to re-run: IF NOT EXISTS / CREATE OR REPLACE / ON CONFLICT.
-- ============================================================

-- ---------- user_budgets (cross-device monthly cap) ----------
create table if not exists public.user_budgets (
  user_id            uuid primary key references auth.users(id) on delete cascade,
  monthly_budget_usd numeric(12,4),
  updated_at         timestamptz not null default now()
);
alter table public.user_budgets enable row level security;
drop policy if exists "own user_budgets all" on public.user_budgets;
create policy "own user_budgets all" on public.user_budgets
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- budget_reservations (atomic task-level holds) ----------
create table if not exists public.budget_reservations (
  id                uuid primary key default gen_random_uuid(),
  user_id           uuid not null references auth.users(id) on delete cascade,
  client_ref        text,                    -- browser local_id (idempotency key)
  amount_usd        numeric(12,6) not null default 0,
  status            text not null default 'reserved'
                    check (status in ('reserved','settled','released')),
  settled_cost_usd  numeric(12,6),           -- actual cost when settled
  remaining_before  numeric(12,6),           -- allowance snapshot before this hold
  created_at        timestamptz not null default now(),
  updated_at        timestamptz not null default now()
);
create unique index if not exists idx_budget_res_user_ref
  on public.budget_reservations(user_id, client_ref);
create index if not exists idx_budget_res_user_status
  on public.budget_reservations(user_id, status);
alter table public.budget_reservations enable row level security;
drop policy if exists "own budget_reservations all" on public.budget_reservations;
create policy "own budget_reservations all" on public.budget_reservations
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- center_tasks: reservation bookkeeping columns ----------
alter table public.center_tasks add column if not exists reserved_usd numeric(12,6) not null default 0;
alter table public.center_tasks add column if not exists released_usd numeric(12,6) not null default 0;

-- ---------- exactly-once settlement: one usage row per req_id ----------
-- opSyncUsage already tolerates insert failures (local log is saved first).
-- If historical duplicates ever existed, deduplicate before creating the
-- index; creation failing loudly is preferred over silent double billing.
create unique index if not exists idx_usage_req_id_unique
  on public.usage_records(req_id)
  where req_id is not null;

-- ---------- atomic reservation RPC ----------
-- Returns the remaining allowance BEFORE this reservation (numeric), or
-- NULL when the user has no budget configured (no enforcement).
-- Raises 'BUDGET_EXCEEDED' when the cap would be exceeded.
-- Concurrency: the SELECT ... FOR UPDATE on user_budgets serializes
-- concurrent reserve calls for the same user, so two tasks can never both
-- pass the cap check (the check and the insert commit atomically).
create or replace function public.reserve_budget(p_client_ref text, p_amount numeric)
returns numeric
language plpgsql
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

-- ---------- finalize reservation (settle or release, idempotent) ----------
-- p_cost > 0 → 'settled' with the actual cost; p_cost = 0 → 'released'.
-- Only transitions from 'reserved', so repeated callbacks are no-ops.
create or replace function public.finalize_reservation(p_client_ref text, p_cost numeric)
returns void
language plpgsql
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

-- ---------- snapshot for the Cost Optimizer UI (cloud numbers) ----------
-- Returns one json row {cap, spent, reserved, remaining}; no row when the
-- user has no budget configured (frontend falls back to the local cache).
create or replace function public.budget_snapshot()
returns json
language sql
stable
as $$
  select json_build_object(
    'cap', b.monthly_budget_usd,
    'spent', (select coalesce(sum(cost_usd), 0) from public.usage_records
              where user_id = auth.uid() and created_at >= date_trunc('month', now())),
    'reserved', (select coalesce(sum(amount_usd), 0) from public.budget_reservations
              where user_id = auth.uid() and status = 'reserved'),
    'remaining', b.monthly_budget_usd
       - (select coalesce(sum(cost_usd), 0) from public.usage_records
          where user_id = auth.uid() and created_at >= date_trunc('month', now()))
       - (select coalesce(sum(amount_usd), 0) from public.budget_reservations
          where user_id = auth.uid() and status = 'reserved')
  )
  from public.user_budgets b
  where b.user_id = auth.uid() and b.monthly_budget_usd is not null;
$$;

-- ---------- grants (RLS still restricts rows) ----------
grant select, insert, update, delete on public.user_budgets, public.budget_reservations to anon, authenticated;
grant execute on function public.reserve_budget(text, numeric),
  public.finalize_reservation(text, numeric), public.budget_snapshot() to anon, authenticated;
