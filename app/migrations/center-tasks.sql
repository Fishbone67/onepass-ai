-- ============================================================
-- P0-1: Unified task lifecycle for all feature centers
-- Reuses the existing seven-state system from agent_tasks
-- (planning/running/paused/review/completed/failed/cancelled).
-- One row per center task; assets and generation_jobs link back
-- via center_task_id / meta.task_id. RLS: user_id isolation.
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
  budget_usd    numeric(12,4) not null default 0,
  spent_usd     numeric(12,6) not null default 0,
  error         text,
  created_at    timestamptz not null default now(),
  started_at    timestamptz,
  finished_at   timestamptz,
  updated_at    timestamptz not null default now()
);
create index if not exists idx_center_tasks_user on public.center_tasks(user_id, created_at desc);
create index if not exists idx_center_tasks_status on public.center_tasks(user_id, status);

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
