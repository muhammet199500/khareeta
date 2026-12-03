-- tevhidim-test only. Welcome v2: claim / session / admin functions, then least-privilege grants.
create unique index if not exists welcome_people_code_hash_key on public.welcome_people (code_hash);
create unique index if not exists welcome_devices_token_hash_key on public.welcome_devices (token_hash);
create index if not exists welcome_attempts_src_at on public.welcome_attempts (src, at);

create or replace function public.welcome_claim(p_code text, p_src text, p_token text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare s text := public._w_hash('src:' || coalesce(p_src, '?'));
        n int; r public.welcome_people; d public.welcome_devices; tok text;
begin
  delete from public.welcome_attempts where at < now() - interval '1 day';
  select count(*) into n from public.welcome_attempts where src = s and at > now() - interval '15 minutes';
  if n >= 10 then return json_build_object('ok', false, 'limited', true); end if;
  insert into public.welcome_attempts (src) values (s);
  if length(public._w_norm(p_code)) <> 12 then return json_build_object('ok', false); end if;
  select * into r from public.welcome_people
   where code_hash = public._w_hash(public._w_norm(p_code)) and revoked_at is null;
  if not found then return json_build_object('ok', false); end if;
  -- same browser asking again: keep its device, renew it
  if p_token is not null then
    select * into d from public.welcome_devices
     where token_hash = public._w_tok_hash(p_token) and person_id = r.id
       and revoked_at is null and expires_at > now();
    if found then
      update public.welcome_devices set last_seen = now(), expires_at = now() + interval '180 days' where id = d.id;
      return json_build_object('ok', true, 'token', p_token, 'p', public._w_profile(r));
    end if;
  end if;
  select count(*) into n from public.welcome_devices
   where person_id = r.id and revoked_at is null and expires_at > now();
  if n >= r.max_devices then return json_build_object('ok', false, 'full', true); end if;
  tok := encode(extensions.gen_random_bytes(32), 'hex');
  insert into public.welcome_devices (person_id, token_hash) values (r.id, public._w_tok_hash(tok));
  return json_build_object('ok', true, 'token', tok, 'p', public._w_profile(r));
end $$;

create or replace function public.welcome_session(p_token text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare d public.welcome_devices; r public.welcome_people;
begin
  select * into d from public.welcome_devices
   where token_hash = public._w_tok_hash(coalesce(p_token, '')) and revoked_at is null and expires_at > now();
  if not found then return json_build_object('ok', false, 'revoked', true); end if;
  select * into r from public.welcome_people where id = d.person_id and revoked_at is null;
  if not found then return json_build_object('ok', false, 'revoked', true); end if;
  update public.welcome_devices set last_seen = now(), expires_at = now() + interval '180 days' where id = d.id;
  return json_build_object('ok', true, 'p', public._w_profile(r));
end $$;

create or replace function public.welcome_admin_check(p_token text)
returns boolean language sql stable security definer set search_path = public, extensions as $$
  select coalesce(length(p_token) >= 32 and (select admin_token_hash from public.welcome_config) = public._w_tok_hash(p_token), false)
$$;

create or replace function public.welcome_admin_issue(p_name_ar text, p_name_tr text, p_gender text, p_msg_ar text, p_msg_tr text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare c text; i uuid;
begin
  if coalesce(trim(p_name_ar), '') = '' or coalesce(trim(p_name_tr), '') = '' then raise exception 'names required'; end if;
  if coalesce(p_gender, 'm') not in ('m', 'f') then raise exception 'bad gender'; end if;
  loop
    c := public._w_new_code();
    exit when not exists (select 1 from public.welcome_people where code_hash = public._w_hash(c));
  end loop;
  insert into public.welcome_people (code_hash, name_ar, name_tr, gender, msg_ar, msg_tr)
  values (public._w_hash(c), trim(p_name_ar), trim(p_name_tr), coalesce(p_gender, 'm'), p_msg_ar, p_msg_tr)
  returning id into i;
  return json_build_object('id', i, 'code', substr(c, 1, 4) || '-' || substr(c, 5, 4) || '-' || substr(c, 9, 4));
end $$;

create or replace function public.welcome_admin_media(p_id uuid, p_kind text, p_path text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if p_kind = 'ar' then update public.welcome_people set audio_ar = p_path where id = p_id;
  elsif p_kind = 'tr' then update public.welcome_people set audio_tr = p_path where id = p_id;
  elsif p_kind = 'photo' then update public.welcome_people set photo = p_path where id = p_id;
  else raise exception 'bad kind'; end if;
end $$;

create or replace function public.welcome_admin_revoke(p_id uuid)
returns void language plpgsql security definer set search_path = public as $$
begin
  update public.welcome_people set revoked_at = now() where id = p_id and revoked_at is null;
  update public.welcome_devices set revoked_at = now() where person_id = p_id and revoked_at is null;
end $$;

-- Least privilege: only the server role may call any welcome function.
do $$ declare f record; begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
           where n.nspname = 'public' and (p.proname like 'welcome\_%' or p.proname like '\_w\_%') loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
