-- ============================================================
-- admin-v1: server-side admin infrastructure
-- ============================================================
-- Replaces the client-side password gate in admin.html with a
-- real server-side authority model:
--   * admin_users  — allowlist of admin user ids (managed by the
--     project owner directly in SQL / Supabase dashboard; there is
--     intentionally NO public write path).
--   * is_admin()   — security-definer check used by RLS and RPCs.
--   * refund_requests admin policies — admins read all requests and
--     decide them only through the admin_decide_refund RPC.
-- Granting admin:  insert into public.admin_users (user_id)
--                  values ('<auth.users.id>');
-- Revoking admin:  delete from public.admin_users where user_id = '...';

create table if not exists public.admin_users (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  granted_at timestamptz not null default now(),
  note       text
);
alter table public.admin_users enable row level security;
-- No public policies at all: only the service role (bypasses RLS) and
-- the is_admin() security-definer function can read this table.
-- (A user could otherwise probe the admin allowlist.)

create or replace function public.is_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.admin_users where user_id = auth.uid()
  );
$$;

revoke all on function public.is_admin() from public;
grant execute on function public.is_admin() to authenticated;

-- ---------- refund_requests: admin read + decide ----------
drop policy if exists "admin refund read" on public.refund_requests;
create policy "admin refund read" on public.refund_requests for select
  using (public.is_admin());

-- Admins never update the table directly: decisions go through the
-- RPC below so the status transition, processed_by and history are
-- enforced server-side.
drop policy if exists "admin refund update" on public.refund_requests;

create or replace function public.admin_decide_refund(
  p_request_id uuid,
  p_decision   text,          -- 'approve' | 'reject'
  p_admin_note text default null
)
returns void
language plpgsql
security definer
set search_path = public
as $$
declare
  v_admin  uuid := auth.uid();
  v_status text;
begin
  if v_admin is null then
    raise exception 'NOT_AUTHENTICATED';
  end if;
  if not public.is_admin() then
    raise exception 'FORBIDDEN_NOT_ADMIN';
  end if;
  if p_decision not in ('approve','reject') then
    raise exception 'INVALID_DECISION';
  end if;

  update public.refund_requests r
    set status       = case p_decision when 'approve' then 'approved' else 'rejected' end,
        admin_note   = coalesce(p_admin_note, r.admin_note),
        processed_by = v_admin::text,
        processed_at = now(),
        history      = r.history || jsonb_build_array(jsonb_build_object(
                         'at',  now(),
                         'by',  v_admin,
                         'action', p_decision,
                         'note',   p_admin_note))
    where r.id = p_request_id
      and r.status = 'pending'
    returning r.status into v_status;

  if v_status is null then
    raise exception 'REQUEST_NOT_FOUND_OR_ALREADY_DECIDED';
  end if;
end;
$$;

revoke all on function public.admin_decide_refund(uuid, text, text) from public, anon;
grant execute on function public.admin_decide_refund(uuid, text, text) to authenticated;
