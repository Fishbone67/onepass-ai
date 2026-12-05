-- OnePass dashboard fix: grant table permissions to authenticated users
-- Paste this whole file into Supabase SQL Editor and click Run.
-- Safe to run multiple times (idempotent).

grant usage on schema public to anon, authenticated;

grant select, insert, update, delete on
  public.profiles,
  public.balances,
  public.balance_transactions,
  public.usage_records,
  public.assets,
  public.generation_jobs,
  public.api_keys,
  public.refund_requests
to authenticated;

-- Row Level Security stays enabled; the own-xxx policies already limit
-- every user to their own rows, so these grants do not expose other users' data.
