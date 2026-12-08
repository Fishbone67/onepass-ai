-- ============================================================
-- P0-1: Unified task lifecycle for all feature centers
--
-- Relationship to agent_tasks (one task system, two layers — NOT two systems):
--   agent_tasks  = long-running backend Agent tasks (AI R&D workbench),
--                  user-entered budget, reserve/settle/release per call.
--   center_tasks = foreground feature-center tasks (workspace / create /
--                  studio tools), budget drawn from the SAME monthly pool
--                  the Cost Optimizer manages (op_budget) and settled
--                  through the SAME usage channel (usage_records via
--                  opxLog). Both share the seven-state model
--                  (planning/running/paused/review/completed/failed/
--                  cancelled), so a center task and an agent task are
--                  comparable rows in one lifecycle model, and both
--                  consume the same monthly allowance — reserve (budget
--                  pre-check), actual settlement (spent_usd from real
--                  usage), and failure release (failed/cancelled rows
--                  keep spent_usd only for cost actually incurred) are
--                  wired through the same path.
--
-- One row per center task; assets and generation_jobs link back
-- via center_task_id. RLS: user_id isolation.
-- client_ref stores the browser-side local_id so the dashboard can
-- deduplicate cloud rows against the local mirror (no double display).
--
-- P0-1 round 2 — budget columns are SNAPSHOT bookkeeping, not the ledger:
--   budget_usd    remaining monthly allowance at task start (cap snapshot;
--                 NULL = user set no budget — never faked as 0)
--   reserved_usd  amount atomically reserved for this task (the reservation
--                 itself lives in budget_reservations, see
--                 migrations/budget-reservations.sql — this column existing
--                 does NOT mean a reservation was made)
--   spent_usd     actual settled cost (exactly once, via usage_records)
--   released_usd  reserved_usd - spent_usd returned to the pool
-- ============================================================

create table if not exists public.center_tasks (
  id            uuid primary key default gen_random_uuid(),
  user_id       uuid not null references auth.users(id) on delete cascade,
  center        text not null,               -- which feature center launched it
  tool          text not null default '',    -- tool identifier inside the center
  title         text not null default '',
  input_summary text default '',
  status        text not null default 'planning'
                check (status in ('planning','running','paused','review','completed','failed','cancelled')),
  budget_usd    numeric(12,4),               -- remaining monthly allowance at start; NULL = user set no budget (never fake 0)
  spent_usd     numeric(12,6) not null default 0,
  error         text,
  client_ref    text,                        -- browser local_id, used for cloud/local dedup
  created_at    timestamptz not null default now(),
  started_at    timestamptz,
  finished_at   timestamptz,
  updated_at    timestamptz not null default now()
);
create index if not exists idx_center_tasks_user on public.center_tasks(user_id, created_at desc);
create index if not exists idx_center_tasks_status on public.center_tasks(user_id, status);
create index if not exists idx_center_tasks_client_ref on public.center_tasks(user_id, client_ref);

-- Link existing artifact tables back to the unified task
alter table public.generation_jobs add column if not exists center_task_id uuid references public.center_tasks(id) on delete set null;
alter table public.assets         add column if not exists center_task_id uuid references public.center_tasks(id) on delete set null;

-- Row Level Security: same isolation model as every other user table.
-- generation_jobs and assets already have RLS + policies in schema.sql
-- ("own jobs all" / "own assets all") — do not duplicate them here.
alter table public.center_tasks enable row level security;

drop policy if exists "center_tasks_user_isolation" on public.center_tasks;
create policy "center_tasks_user_isolation" on public.center_tasks
  for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
