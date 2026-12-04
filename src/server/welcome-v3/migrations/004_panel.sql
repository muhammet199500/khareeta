-- Admin panel (v4, TEST project first). Replaces the static admin token with:
--  * Supabase Auth sign-in + TOTP (server requires aal2 on every call, checked against auth.sessions, not the JWT alone);
--  * an owner allow-list (welcome_admins);
--  * a server-side 15-minute idle limit per admin session (the session is deleted when it goes idle);
--  * step-up: dangerous actions need a fresh TOTP verified AFTER a one-time ticket bound to that action and target;
--  * an append-only audit log (no codes, no tokens, no secrets).
-- Nothing here stores a code in clear: only the keyed hash (made in the function) and the last 4 characters for search.

alter table public.welcome_people add column if not exists code_tail text check (code_tail ~ '^[A-Z0-9]{4}$');

create table if not exists public.welcome_admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  added_at timestamptz not null default now()
);
create table if not exists public.welcome_admin_sessions (
  session_id uuid primary key,
  user_id uuid not null,
  last_seen timestamptz not null default now()
);
create table if not exists public.welcome_stepup (
  ticket_hash text primary key,
  user_id uuid not null,
  session_id uuid not null,
  action text not null,
  target text not null,
  created_at timestamptz not null default now(),
  used_at timestamptz
);
create table if not exists public.welcome_audit (
  id bigserial primary key,
  at timestamptz not null default now(),
  actor uuid,
  action text not null,
  target text,
  ok boolean not null,
  detail jsonb
);
alter table public.welcome_admins enable row level security;
alter table public.welcome_admin_sessions enable row level security;
alter table public.welcome_stepup enable row level security;
alter table public.welcome_audit enable row level security;
revoke all on public.welcome_admins, public.welcome_admin_sessions, public.welcome_stepup, public.welcome_audit from public, anon, authenticated;
-- The audit log can only grow: no update/delete/truncate for the server role, and a trigger refuses them anyway.
revoke update, delete, truncate on public.welcome_audit from service_role;
create or replace function public._w_audit_locked() returns trigger language plpgsql set search_path = '' as $$
begin raise exception 'audit log is append-only'; end $$;
drop trigger if exists welcome_audit_lock on public.welcome_audit;
create trigger welcome_audit_lock before update or delete on public.welcome_audit for each row execute function public._w_audit_locked();
drop trigger if exists welcome_audit_lock_t on public.welcome_audit;
create trigger welcome_audit_lock_t before truncate on public.welcome_audit for each statement execute function public._w_audit_locked();

-- Gate for every panel call. p_session/p_user come from a JWT that the function has already verified with Auth.
create or replace function public.welcome_panel_gate(p_user uuid, p_session uuid)
returns json language plpgsql security definer set search_path = '' as $$
declare s record; seen timestamptz;
begin
  if not exists (select 1 from public.welcome_admins where user_id = p_user) then
    return json_build_object('ok', false, 'why', 'not_admin');
  end if;
  select id, user_id, aal, not_after, created_at into s from auth.sessions where id = p_session and user_id = p_user;
  if not found then return json_build_object('ok', false, 'why', 'no_session'); end if;
  if s.not_after is not null and s.not_after < now() then return json_build_object('ok', false, 'why', 'expired'); end if;
  if s.aal::text <> 'aal2' then return json_build_object('ok', false, 'why', 'need_mfa'); end if;
  select last_seen into seen from public.welcome_admin_sessions where session_id = p_session;
  if seen is null then seen := s.created_at; end if;
  if seen < now() - interval '15 minutes' then
    delete from auth.sessions where id = p_session;            -- idle: the session is ended on the server
    delete from public.welcome_admin_sessions where session_id = p_session;
    return json_build_object('ok', false, 'why', 'idle');
  end if;
  insert into public.welcome_admin_sessions(session_id, user_id, last_seen) values (p_session, p_user, now())
    on conflict (session_id) do update set last_seen = now();
  return json_build_object('ok', true);
end $$;

-- Step-up, part 1: a one-time ticket for one action on one target, valid 5 minutes.
create or replace function public.welcome_panel_stepup_begin(p_user uuid, p_session uuid, p_ticket_hash text, p_action text, p_target text)
returns json language plpgsql security definer set search_path = '' as $$
begin
  delete from public.welcome_stepup where created_at < now() - interval '1 day';
  insert into public.welcome_stepup(ticket_hash, user_id, session_id, action, target) values (p_ticket_hash, p_user, p_session, p_action, p_target);
  return json_build_object('ok', true);
end $$;

-- Step-up, part 2: the ticket must match the action and target, be unused, under 5 minutes old, and the session must
-- have verified TOTP AFTER the ticket was made (auth.mfa_amr_claims is written by Auth when the code is verified).
create or replace function public.welcome_panel_stepup_use(p_user uuid, p_session uuid, p_ticket_hash text, p_action text, p_target text)
returns json language plpgsql security definer set search_path = '' as $$
declare t record; mfa_at timestamptz;
begin
  select * into t from public.welcome_stepup where ticket_hash = p_ticket_hash for update;
  if not found or t.used_at is not null then return json_build_object('ok', false, 'why', 'ticket'); end if;
  if t.user_id <> p_user or t.session_id <> p_session or t.action <> p_action or t.target <> p_target then
    return json_build_object('ok', false, 'why', 'mismatch');
  end if;
  if t.created_at < now() - interval '5 minutes' then return json_build_object('ok', false, 'why', 'late'); end if;
  select max(greatest(created_at, updated_at)) into mfa_at from auth.mfa_amr_claims
   where session_id = p_session and authentication_method = 'totp';
  if mfa_at is null or mfa_at < t.created_at then return json_build_object('ok', false, 'why', 'need_fresh_mfa'); end if;
  update public.welcome_stepup set used_at = now() where ticket_hash = p_ticket_hash;
  return json_build_object('ok', true);
end $$;

create or replace function public.welcome_panel_audit(p_actor uuid, p_action text, p_target text, p_ok boolean, p_detail jsonb)
returns void language sql security definer set search_path = '' as $$
  insert into public.welcome_audit(actor, action, target, ok, detail) values (p_actor, p_action, p_target, p_ok, p_detail);
$$;

create or replace function public.welcome_panel_audit_list(p_limit int)
returns json language sql security definer set search_path = '' as $$
  select coalesce(json_agg(a order by a.id desc), '[]'::json) from
   (select id, at, actor, action, target, ok, detail from public.welcome_audit order by id desc limit least(greatest(p_limit, 1), 200)) a;
$$;

create or replace function public.welcome_panel_list()
returns json language sql security definer set search_path = '' as $$
  select coalesce(json_agg(json_build_object(
    'id', p.id, 'name_ar', p.name_ar, 'name_tr', p.name_tr, 'tail', p.code_tail, 'created', p.created_at,
    'revoked', p.revoked_at is not null,
    'devices', (select count(*) from public.welcome_devices d where d.person_id = p.id and d.revoked_at is null and d.expires_at > now()),
    'ever_used', exists (select 1 from public.welcome_devices d where d.person_id = p.id),
    'last_seen', (select max(last_seen) from public.welcome_devices d where d.person_id = p.id)) order by p.created_at desc), '[]'::json)
  from public.welcome_people p;
$$;

create or replace function public.welcome_panel_issue(p_code_hash text, p_tail text, p_name_ar text, p_name_tr text, p_gender text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare i uuid;
begin
  insert into public.welcome_people(code_hash, code_tail, name_ar, name_tr, gender) values (p_code_hash, p_tail, p_name_ar, p_name_tr, p_gender) returning id into i;
  return i;
end $$;

-- Lost card: the old code stops at once (new hash), every device of the person is signed out.
create or replace function public.welcome_panel_replace(p_id uuid, p_code_hash text, p_tail text)
returns boolean language plpgsql security definer set search_path = '' as $$
begin
  update public.welcome_people set code_hash = p_code_hash, code_tail = p_tail where id = p_id and revoked_at is null;
  if not found then return false; end if;
  update public.welcome_devices set revoked_at = now() where person_id = p_id and revoked_at is null;
  return true;
end $$;

-- Emergency: sign every student out of every device (codes stay valid; each student signs in again).
create or replace function public.welcome_panel_signout_everyone()
returns int language plpgsql security definer set search_path = '' as $$
declare n int;
begin
  update public.welcome_devices set revoked_at = now() where revoked_at is null;
  get diagnostics n = row_count; return n;
end $$;

create or replace function public.welcome_panel_signout_admin(p_session uuid)
returns void language sql security definer set search_path = '' as $$
  delete from auth.sessions where id = p_session; delete from public.welcome_admin_sessions where session_id = p_session;
$$;

do $$ declare f record; begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
            where n.nspname = 'public' and (p.proname like 'welcome_panel_%' or p.proname = '_w_audit_locked') loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
