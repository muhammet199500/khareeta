-- Hardening after the independent review of 004 (TEST project first).
-- 1) The owner's authenticator is pinned: every call and every step-up must come from a session verified with THAT
--    factor, and the account must have no other verified factor. A thief holding a token who adds their own
--    authenticator (or removes the owner's) is refused, and an alert is written.
-- 2) One fresh TOTP approves exactly one ticket, and only a TOTP newer than the ticket's own baseline (both read from
--    Auth's clock, so no clock-skew dependency).
-- 3) Issuing codes is capped per hour.
alter table public.welcome_admins add column if not exists factor_id uuid;
alter table public.welcome_stepup add column if not exists baseline timestamptz;
alter table public.welcome_stepup add column if not exists mfa_used timestamptz;
create unique index if not exists welcome_stepup_one_mfa on public.welcome_stepup(session_id, mfa_used) where mfa_used is not null;
revoke all on sequence public.welcome_audit_id_seq from public, anon, authenticated;

create or replace function public._w_factor_ok(p_user uuid, p_session uuid)
returns text language plpgsql stable security definer set search_path = '' as $$
declare pinned uuid; used uuid; n int;
begin
  select factor_id into pinned from public.welcome_admins where user_id = p_user;
  if pinned is null then return 'not_pinned'; end if;
  select factor_id into used from auth.sessions where id = p_session;
  if used is distinct from pinned then return 'factor_mismatch'; end if;
  select count(*) into n from auth.mfa_factors where user_id = p_user and status::text = 'verified';
  if n <> 1 or not exists (select 1 from auth.mfa_factors where id = pinned and user_id = p_user and status::text = 'verified') then
    return 'factor_changed';
  end if;
  return null;
end $$;

create or replace function public.welcome_panel_gate(p_user uuid, p_session uuid)
returns json language plpgsql security definer set search_path = '' as $$
declare s record; seen timestamptz; bad text;
begin
  if not exists (select 1 from public.welcome_admins where user_id = p_user) then
    return json_build_object('ok', false, 'why', 'not_admin');
  end if;
  select id, user_id, aal, not_after, created_at, updated_at into s from auth.sessions where id = p_session and user_id = p_user;
  if not found then return json_build_object('ok', false, 'why', 'no_session'); end if;
  if s.not_after is not null and s.not_after < now() then return json_build_object('ok', false, 'why', 'expired'); end if;
  if s.aal::text <> 'aal2' then return json_build_object('ok', false, 'why', 'need_mfa'); end if;
  bad := public._w_factor_ok(p_user, p_session);
  if bad is not null then
    -- Someone changed the authenticators of the admin account: end this session and raise an alert.
    delete from auth.sessions where id = p_session;
    insert into public.welcome_alerts(kind, n) values ('admin_' || bad, 1);
    return json_build_object('ok', false, 'why', bad);
  end if;
  delete from public.welcome_admin_sessions where last_seen < now() - interval '1 day';
  select last_seen into seen from public.welcome_admin_sessions where session_id = p_session;
  if seen is null then seen := greatest(s.created_at, coalesce(s.updated_at, s.created_at)); end if;
  if seen < now() - interval '15 minutes' then
    delete from auth.sessions where id = p_session;
    delete from public.welcome_admin_sessions where session_id = p_session;
    return json_build_object('ok', false, 'why', 'idle');
  end if;
  insert into public.welcome_admin_sessions(session_id, user_id, last_seen) values (p_session, p_user, now())
    on conflict (session_id) do update set last_seen = now();
  return json_build_object('ok', true);
end $$;

create or replace function public.welcome_panel_stepup_begin(p_user uuid, p_session uuid, p_ticket_hash text, p_action text, p_target text)
returns json language plpgsql security definer set search_path = '' as $$
declare b timestamptz;
begin
  delete from public.welcome_stepup where created_at < now() - interval '1 day';
  select max(greatest(created_at, updated_at)) into b from auth.mfa_amr_claims where session_id = p_session and authentication_method = 'totp';
  insert into public.welcome_stepup(ticket_hash, user_id, session_id, action, target, baseline)
    values (p_ticket_hash, p_user, p_session, p_action, p_target, coalesce(b, '-infinity'));
  return json_build_object('ok', true);
end $$;

create or replace function public.welcome_panel_stepup_use(p_user uuid, p_session uuid, p_ticket_hash text, p_action text, p_target text)
returns json language plpgsql security definer set search_path = '' as $$
declare t record; mfa_at timestamptz; bad text;
begin
  select * into t from public.welcome_stepup where ticket_hash = p_ticket_hash for update;
  if not found or t.used_at is not null then return json_build_object('ok', false, 'why', 'ticket'); end if;
  if t.user_id <> p_user or t.session_id <> p_session or t.action <> p_action or t.target <> p_target then
    return json_build_object('ok', false, 'why', 'mismatch');
  end if;
  if t.created_at < now() - interval '5 minutes' then return json_build_object('ok', false, 'why', 'late'); end if;
  bad := public._w_factor_ok(p_user, p_session);
  if bad is not null then return json_build_object('ok', false, 'why', bad); end if;
  select max(greatest(created_at, updated_at)) into mfa_at from auth.mfa_amr_claims
   where session_id = p_session and authentication_method = 'totp';
  if mfa_at is null or t.baseline is null or mfa_at <= t.baseline then return json_build_object('ok', false, 'why', 'need_fresh_mfa'); end if;
  if exists (select 1 from public.welcome_stepup where session_id = p_session and mfa_used = mfa_at) then
    return json_build_object('ok', false, 'why', 'need_fresh_mfa');   -- that code already approved another action
  end if;
  update public.welcome_stepup set used_at = now(), mfa_used = mfa_at where ticket_hash = p_ticket_hash;
  return json_build_object('ok', true);
end $$;

create or replace function public.welcome_panel_issue(p_code_hash text, p_tail text, p_name_ar text, p_name_tr text, p_gender text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare i uuid;
begin
  if p_code_hash !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  if (select count(*) from public.welcome_audit where action = 'issue' and ok and at > now() - interval '1 hour') >= 30 then
    raise exception 'issue_limit';
  end if;
  insert into public.welcome_people(code_hash, code_tail, name_ar, name_tr, gender) values (p_code_hash, p_tail, p_name_ar, p_name_tr, p_gender) returning id into i;
  return i;
end $$;

do $$ declare f record; begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
            where n.nspname = 'public' and (p.proname like 'welcome_panel_%' or p.proname like '\_w\_%') loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
