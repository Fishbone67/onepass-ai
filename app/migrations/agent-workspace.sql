-- ============================================================
-- OnePass — AI Agent Workspace schema (Phase 2)
-- Run in: Supabase Dashboard -> SQL Editor -> New query
-- Safe to re-run: IF NOT EXISTS / CREATE OR REPLACE everywhere,
--   and every policy is dropped before re-created (idempotent).
-- Existing tables are only topped up with missing columns
--   (ADD COLUMN IF NOT EXISTS) — no data is ever deleted or overwritten.
-- Every user-data table has RLS with auth.uid() isolation.
-- No service_role key is used or required by the frontend.
-- ============================================================

-- ---------- agent_definitions (agent roster, public read) ----------
create table if not exists public.agent_definitions (
  id            uuid primary key default gen_random_uuid(),
  agent_key     text not null unique,            -- master|research|coding|writing|review|operations|data
  name          text not null,
  role_desc     text not null default '',
  default_model text,
  is_active     boolean not null default true,
  created_at    timestamptz not null default now()
);
-- Top up missing columns if an older version of this table already exists
alter table public.agent_definitions add column if not exists role_desc     text not null default '';
alter table public.agent_definitions add column if not exists default_model text;
alter table public.agent_definitions add column if not exists is_active     boolean not null default true;
alter table public.agent_definitions add column if not exists created_at    timestamptz not null default now();
alter table public.agent_definitions enable row level security;
drop policy if exists "agent defs public read" on public.agent_definitions;
-- Public read is intentional: this table only holds the static agent roster
-- (key, name, description, default model). No user data, no secrets.
create policy "agent defs public read" on public.agent_definitions for select using (true);

-- ---------- agent_tasks (user's top-level goals) ----------
create table if not exists public.agent_tasks (
  id              uuid primary key default gen_random_uuid(),
  user_id         uuid not null references auth.users(id) on delete cascade,
  title           text not null,
  goal            text not null,
  requirements    text default '',
  expected_output text default '',
  status          text not null default 'planning' check (status in ('planning','running','paused','review','completed','failed','cancelled')),
  tier            text not null default 'standard' check (tier in ('economy','standard','premium')),
  budget_usd      numeric(12,4) not null default 0.5,
  spent_usd       numeric(12,6) not null default 0,
  plan            jsonb default '{}'::jsonb,
  final_output    text,
  error           text,
  created_at      timestamptz not null default now(),
  updated_at      timestamptz not null default now(),
  started_at      timestamptz,
  finished_at     timestamptz
);
-- Top up missing columns if an older version of this table already exists
alter table public.agent_tasks add column if not exists requirements    text default '';
alter table public.agent_tasks add column if not exists expected_output text default '';
alter table public.agent_tasks add column if not exists tier            text not null default 'standard';
alter table public.agent_tasks add column if not exists budget_usd      numeric(12,4) not null default 0.5;
alter table public.agent_tasks add column if not exists spent_usd       numeric(12,6) not null default 0;
alter table public.agent_tasks add column if not exists plan            jsonb default '{}'::jsonb;
alter table public.agent_tasks add column if not exists final_output    text;
alter table public.agent_tasks add column if not exists error           text;
alter table public.agent_tasks add column if not exists updated_at      timestamptz not null default now();
alter table public.agent_tasks add column if not exists started_at      timestamptz;
alter table public.agent_tasks add column if not exists finished_at     timestamptz;
create index if not exists idx_agent_tasks_user on public.agent_tasks(user_id, created_at desc);
alter table public.agent_tasks enable row level security;
drop policy if exists "own agent_tasks all" on public.agent_tasks;
create policy "own agent_tasks all" on public.agent_tasks for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- agent_subtasks (plan steps assigned to agents) ----------
create table if not exists public.agent_subtasks (
  id          uuid primary key default gen_random_uuid(),
  task_id     uuid not null references public.agent_tasks(id) on delete cascade,
  user_id     uuid not null references auth.users(id) on delete cascade,
  seq         int not null,
  agent_key   text not null,
  title       text not null,
  instruction text not null default '',
  depends_on  int[] default '{}',
  status      text not null default 'pending' check (status in ('pending','running','done','failed','cancelled')),
  result      text,
  review_note text,
  model       text,
  error       text,
  attempts    int not null default 0,
  tokens_in   bigint default 0,
  tokens_out  bigint default 0,
  cost_usd    numeric(12,6) default 0,
  duration_ms bigint default 0,
  created_at  timestamptz not null default now(),
  finished_at timestamptz,
  unique (task_id, seq)
);
-- Top up missing columns if an older version of this table already exists
alter table public.agent_subtasks add column if not exists instruction text not null default '';
alter table public.agent_subtasks add column if not exists depends_on  int[] default '{}';
alter table public.agent_subtasks add column if not exists status      text not null default 'pending';
alter table public.agent_subtasks add column if not exists result      text;
alter table public.agent_subtasks add column if not exists review_note text;
alter table public.agent_subtasks add column if not exists model       text;
alter table public.agent_subtasks add column if not exists error       text;
alter table public.agent_subtasks add column if not exists attempts    int not null default 0;
alter table public.agent_subtasks add column if not exists tokens_in   bigint default 0;
alter table public.agent_subtasks add column if not exists tokens_out  bigint default 0;
alter table public.agent_subtasks add column if not exists cost_usd    numeric(12,6) default 0;
alter table public.agent_subtasks add column if not exists duration_ms bigint default 0;
alter table public.agent_subtasks add column if not exists finished_at timestamptz;
create index if not exists idx_agent_subtasks_task on public.agent_subtasks(task_id, seq);
alter table public.agent_subtasks enable row level security;
drop policy if exists "own agent_subtasks all" on public.agent_subtasks;
create policy "own agent_subtasks all" on public.agent_subtasks for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- agent_messages (collaboration log between agents) ----------
create table if not exists public.agent_messages (
  id         uuid primary key default gen_random_uuid(),
  task_id    uuid not null references public.agent_tasks(id) on delete cascade,
  user_id    uuid not null references auth.users(id) on delete cascade,
  from_agent text not null,
  to_agent   text not null default 'user',
  kind       text not null default 'info' check (kind in ('plan','handoff','result','review','revision','error','system','final')),
  content    text not null default '',
  created_at timestamptz not null default now()
);
-- Top up missing columns if an older version of this table already exists
alter table public.agent_messages add column if not exists to_agent   text not null default 'user';
alter table public.agent_messages add column if not exists kind       text not null default 'info';
alter table public.agent_messages add column if not exists content    text not null default '';
create index if not exists idx_agent_messages_task on public.agent_messages(task_id, created_at);
alter table public.agent_messages enable row level security;
drop policy if exists "own agent_messages all" on public.agent_messages;
create policy "own agent_messages all" on public.agent_messages for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- agent_runs (every real model call, for cost audit) ----------
create table if not exists public.agent_runs (
  id                uuid primary key default gen_random_uuid(),
  task_id           uuid not null references public.agent_tasks(id) on delete cascade,
  subtask_id        uuid references public.agent_subtasks(id) on delete set null,
  user_id           uuid not null references auth.users(id) on delete cascade,
  agent_key         text not null,
  model             text not null,
  status            text not null default 'running' check (status in ('running','done','failed','cancelled')),
  error             text,
  prompt_tokens     bigint default 0,
  completion_tokens bigint default 0,
  cost_usd          numeric(12,6) default 0,
  duration_ms       bigint default 0,
  created_at        timestamptz not null default now()
);
-- Top up missing columns if an older version of this table already exists
alter table public.agent_runs add column if not exists subtask_id        uuid references public.agent_subtasks(id) on delete set null;
alter table public.agent_runs add column if not exists status            text not null default 'running';
alter table public.agent_runs add column if not exists error             text;
alter table public.agent_runs add column if not exists prompt_tokens     bigint default 0;
alter table public.agent_runs add column if not exists completion_tokens bigint default 0;
alter table public.agent_runs add column if not exists cost_usd          numeric(12,6) default 0;
alter table public.agent_runs add column if not exists duration_ms       bigint default 0;
create index if not exists idx_agent_runs_task on public.agent_runs(task_id, created_at);
alter table public.agent_runs enable row level security;
drop policy if exists "own agent_runs all" on public.agent_runs;
create policy "own agent_runs all" on public.agent_runs for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- agent_artifacts (final deliverables) ----------
create table if not exists public.agent_artifacts (
  id         uuid primary key default gen_random_uuid(),
  task_id    uuid not null references public.agent_tasks(id) on delete cascade,
  user_id    uuid not null references auth.users(id) on delete cascade,
  kind       text not null default 'text' check (kind in ('text','code','file','image','video')),
  title      text not null default 'Deliverable',
  content    text not null default '',
  meta       jsonb default '{}'::jsonb,
  created_at timestamptz not null default now()
);
-- Top up missing columns if an older version of this table already exists
alter table public.agent_artifacts add column if not exists kind       text not null default 'text';
alter table public.agent_artifacts add column if not exists title      text not null default 'Deliverable';
alter table public.agent_artifacts add column if not exists content    text not null default '';
alter table public.agent_artifacts add column if not exists meta       jsonb default '{}'::jsonb;
create index if not exists idx_agent_artifacts_task on public.agent_artifacts(task_id, created_at);
alter table public.agent_artifacts enable row level security;
drop policy if exists "own agent_artifacts all" on public.agent_artifacts;
create policy "own agent_artifacts all" on public.agent_artifacts for all using (auth.uid() = user_id) with check (auth.uid() = user_id);

-- ---------- seed the 7 first-generation agents ----------
insert into public.agent_definitions (agent_key, name, role_desc, default_model) values
  ('master',     'Master Agent',     'Understand the goal, judge complexity, plan steps, create subtasks, pick agents, coordinate, verify and deliver.', 'deepseek/deepseek-chat-v3.1'),
  ('research',   'Research Agent',   'Research topics, analyse options, compare solutions, produce sourced research reports.', 'deepseek/deepseek-chat-v3.1'),
  ('coding',     'Coding Agent',     'Write code, find bugs, fix errors, generate project files and tests.', 'deepseek/deepseek-chat-v3.1'),
  ('writing',    'Writing Agent',    'Copywriting, articles, product intros, business plans, scripts, multilingual content.', 'deepseek/deepseek-chat-v3.1'),
  ('review',     'Review Agent',     'Check outputs for logic errors, quality and completeness; flag unverified claims; request revisions.', 'deepseek/deepseek-chat-v3.1'),
  ('operations', 'Operations Agent', 'Growth plans, user-needs analysis, feature planning, market research, content calendars.', 'deepseek/deepseek-chat-v3.1'),
  ('data',       'Data Agent',       'Data cleaning, analysis, tables, cost and progress analysis.', 'deepseek/deepseek-chat-v3.1')
on conflict (agent_key) do nothing;

-- ---------- Grants (required for the API; RLS still restricts rows) ----------
grant select, insert, update, delete on public.agent_definitions,
  public.agent_tasks, public.agent_subtasks, public.agent_messages,
  public.agent_runs, public.agent_artifacts to anon, authenticated;
