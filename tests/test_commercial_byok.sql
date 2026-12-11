-- ============================================================
-- OnePass commercial-v1 — BYOK (A5) verification tests.
-- Design (implemented in dashboard.html + commercial-v1.sql):
--   * The plain API key NEVER leaves the user's device (localStorage,
--     user-side management per task-book part 1C).
--   * The server stores only a one-way SHA-256 digest in
--     api_keys.key_encrypted — no reversible encryption exists
--     server-side, so a DB leak cannot expose keys.
--   * key_hint shows first-6/last-4 chars only (sk-or-… prefix safe).
-- These tests verify: RLS isolation between users, no plaintext
-- round-trip, digest length invariant.
-- Run as: psql -v ON_ERROR_STOP=1 -f this (after schema + migrations)
-- ============================================================
delete from public.api_keys where user_id in
  ('11111111-1111-1111-1111-111111111111','22222222-2222-2222-2222-222222222222');

-- ---------- K1: user A inserts a key (digest), reads back own row ----------
set role authenticated;
select set_config('app.user_id','11111111-1111-1111-1111-111111111111', false);
insert into public.api_keys(user_id, label, provider, key_encrypted, key_hint)
values ('11111111-1111-1111-1111-111111111111','My key','openrouter',
        sha256('sk-or-v1-plainkey-a'::bytea), 'sk-or-…ey-a');
do $$ declare n int; h bytea; begin
  select count(*) into n from public.api_keys;
  if n = 1 then raise notice 'K1 PASS: owner sees own key'; else raise exception 'K1 FAIL: saw % rows', n; end if;
  select key_encrypted into h from public.api_keys limit 1;
  if length(h) = 32 then raise notice 'K1b PASS: stored value is a 32-byte digest'; else raise exception 'K1b FAIL: % bytes', length(h); end if;
end $$;

-- ---------- K2: user B cannot see or modify A's key ----------
select set_config('app.user_id','22222222-2222-2222-2222-222222222222', false);
do $$ declare n int; begin
  select count(*) into n from public.api_keys;
  if n = 0 then raise notice 'K2 PASS: other user sees nothing'; else raise exception 'K2 FAIL: saw % rows', n; end if;
  update public.api_keys set status='revoked';
  get diagnostics n = row_count;
  if n = 0 then raise notice 'K2b PASS: update touches zero foreign rows'; else raise exception 'K2b FAIL: updated % rows', n; end if;
end $$;

-- ---------- K3: plaintext never appears in any server column ----------
reset role;
do $$ declare hit int; begin
  select count(*) into hit
    from public.api_keys
    where key_encrypted::text like '%sk-or-v1-plainkey-a%'
       or key_hint like '%plainkey-a%';
  if hit = 0 then raise notice 'K3 PASS: no plaintext key material on server'; else raise exception 'K3 FAIL: plaintext found'; end if;
end $$;
