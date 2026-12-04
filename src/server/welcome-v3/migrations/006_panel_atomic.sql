-- After the central review of 004/005 (TEST project first).
-- 1) Every sensitive admin action and its audit row are written in ONE transaction: the action cannot succeed
--    without its record (if the record cannot be written, the action is rolled back too).
-- 2) The issue limit (30 codes per hour) holds under simultaneous requests: issuers queue on one lock.
-- 3) Wording: the audit log is append-only for the server and the panel (trigger + no grants). A database
--    superuser (the Supabase owner role) could still disable the trigger; that is outside what this design defends.

drop function if exists public.welcome_panel_issue(text, text, text, text, text);
create or replace function public.welcome_panel_issue(p_actor uuid, p_code_hash text, p_tail text, p_name_ar text, p_name_tr text, p_gender text)
returns json language plpgsql security definer set search_path = '' as $$
declare i uuid;
begin
  if p_code_hash !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  perform pg_advisory_xact_lock(hashtext('welcome_panel_issue'));          -- one issuer at a time: the count below is exact
  if (select count(*) from public.welcome_audit where action = 'issue' and ok and at > now() - interval '1 hour') >= 30 then
    insert into public.welcome_audit(actor, action, target, ok, detail) values (p_actor, 'issue', null, false, '{"why":"limit"}');
    return json_build_object('ok', false, 'why', 'limit');
  end if;
  insert into public.welcome_people(code_hash, code_tail, name_ar, name_tr, gender) values (p_code_hash, p_tail, p_name_ar, p_name_tr, p_gender) returning id into i;
  insert into public.welcome_audit(actor, action, target, ok, detail) values (p_actor, 'issue', right(i::text, 4), true, '{}');
  return json_build_object('ok', true, 'id', i);
end $$;

-- Step-up check + the action + its audit row, all or nothing.
create or replace function public.welcome_panel_exec(p_user uuid, p_session uuid, p_ticket_hash text, p_action text, p_target text,
                                                     p_code_hash text default null, p_tail text default null)
returns json language plpgsql security definer set search_path = '' as $$
declare t record; mfa_at timestamptz; bad text; n int; tgt text := case when p_target = '*' then '*' else right(p_target, 4) end;
begin
  select * into t from public.welcome_stepup where ticket_hash = p_ticket_hash for update;
  if not found or t.used_at is not null then bad := 'ticket';
  elsif t.user_id <> p_user or t.session_id <> p_session or t.action <> p_action or t.target <> p_target then bad := 'mismatch';
  elsif t.created_at < now() - interval '5 minutes' then bad := 'late';
  else
    bad := public._w_factor_ok(p_user, p_session);
    if bad is null then
      select max(greatest(created_at, updated_at)) into mfa_at from auth.mfa_amr_claims where session_id = p_session and authentication_method = 'totp';
      if mfa_at is null or t.baseline is null or mfa_at <= t.baseline
         or exists (select 1 from public.welcome_stepup where session_id = p_session and mfa_used = mfa_at) then bad := 'need_fresh_mfa'; end if;
    end if;
  end if;
  if bad is not null then
    insert into public.welcome_audit(actor, action, target, ok, detail) values (p_user, p_action, tgt, false, json_build_object('why', bad)::jsonb);
    return json_build_object('ok', false, 'why', bad);
  end if;
  update public.welcome_stepup set used_at = now(), mfa_used = mfa_at where ticket_hash = p_ticket_hash;

  if p_action = 'revoke' then
    perform public.welcome_admin_revoke(p_target::uuid);
  elsif p_action = 'reset_devices' then
    n := public.welcome_admin_reset_devices(p_target::uuid);
  elsif p_action = 'replace' then
    if p_code_hash is null or p_code_hash !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
    update public.welcome_people set code_hash = p_code_hash, code_tail = p_tail where id = p_target::uuid and revoked_at is null;
    if not found then
      insert into public.welcome_audit(actor, action, target, ok, detail) values (p_user, p_action, tgt, false, '{"why":"not_found"}');
      return json_build_object('ok', false, 'why', 'not_found');
    end if;
    update public.welcome_devices set revoked_at = now() where person_id = p_target::uuid and revoked_at is null;
  elsif p_action = 'signout_everyone' then
    update public.welcome_devices set revoked_at = now() where revoked_at is null;
    get diagnostics n = row_count;
  elsif p_action in ('pause', 'resume') then
    perform public.welcome_admin_pause(p_action = 'pause');
  else
    raise exception 'unknown action';
  end if;
  insert into public.welcome_audit(actor, action, target, ok, detail)
    values (p_user, p_action, tgt, true, case when n is null then '{}'::jsonb else json_build_object('count', n)::jsonb end);
  return json_build_object('ok', true, 'count', n);
end $$;

-- Signing out records itself in the same transaction.
create or replace function public.welcome_panel_signout_admin(p_session uuid, p_actor uuid default null)
returns void language sql security definer set search_path = '' as $$
  insert into public.welcome_audit(actor, action, target, ok, detail) select p_actor, 'signout_self', null, true, '{}' where p_actor is not null;
  delete from auth.sessions where id = p_session;
  delete from public.welcome_admin_sessions where session_id = p_session;
$$;
drop function if exists public.welcome_panel_signout_admin(uuid);

do $$ declare f record; begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
            where n.nspname = 'public' and (p.proname like 'welcome_panel_%' or p.proname like '\_w\_%') loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
