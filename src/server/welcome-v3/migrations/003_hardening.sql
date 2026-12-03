-- tevhidim-test only. Welcome v3 hardening (after the independent security review of 2026-12-02).
-- 1) Codes and caller addresses arrive already hashed: the edge function hashes them (HMAC-SHA256)
--    with a server secret that lives in the function's environment, never in this database.
--    A copy of the database alone is therefore not enough to test guesses offline.
-- 2) Only failed attempts count against an address; one lock per address stops parallel bursts.
--    Many failures across all addresses leave an alert row (no global lock-out, so nobody can
--    shut everyone out on purpose).
-- 3) Devices expire after 60 days without a visit. When a person's slots are full, a device that
--    has not been seen for 7+ days is replaced (Safari clears site data after 7 days without a visit).
-- 4) The session check answers only "valid" or "revoked": no name, no media links.
-- 5) Admin helpers: delete (to undo a half-finished issue), list devices, reset devices,
--    set a new admin token hash, pause/resume the gate.

alter table public.welcome_config add column if not exists paused boolean not null default false;
create table if not exists public.welcome_alerts (at timestamptz not null default now(), kind text not null, n int);
alter table public.welcome_alerts enable row level security;
revoke all on public.welcome_alerts from public, anon, authenticated;
alter table public.welcome_devices alter column expires_at set default now() + interval '60 days';

create or replace function public.welcome_claim3(p_code_hash text, p_src text, p_token text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare n int; g int; r public.welcome_people; d public.welcome_devices; tok text; old uuid;
begin
  if (select paused from public.welcome_config) then return json_build_object('ok', false, 'busy', true); end if;
  if coalesce(p_code_hash, '') !~ '^[0-9a-f]{64}$' or coalesce(p_src, '') !~ '^[0-9a-f]{64}$' then
    return json_build_object('ok', false);
  end if;
  perform pg_advisory_xact_lock(hashtext(p_src));
  delete from public.welcome_attempts where at < now() - interval '1 day';
  select count(*) into n from public.welcome_attempts where src = p_src and at > now() - interval '15 minutes';
  if n >= 10 then return json_build_object('ok', false, 'limited', true); end if;
  select * into r from public.welcome_people where code_hash = p_code_hash and revoked_at is null;
  if not found then
    insert into public.welcome_attempts (src) values (p_src);
    select count(*) into g from public.welcome_attempts where at > now() - interval '15 minutes';
    if g >= 300 and not exists (select 1 from public.welcome_alerts where kind = 'many-failures' and at > now() - interval '15 minutes') then
      insert into public.welcome_alerts (kind, n) values ('many-failures', g);
    end if;
    return json_build_object('ok', false);
  end if;
  if p_token is not null and length(p_token) <= 128 then
    select * into d from public.welcome_devices
     where token_hash = public._w_tok_hash(p_token) and person_id = r.id and revoked_at is null and expires_at > now();
    if found then
      update public.welcome_devices set last_seen = now(), expires_at = now() + interval '60 days' where id = d.id;
      return json_build_object('ok', true, 'token', p_token, 'p', public._w_profile(r));
    end if;
  end if;
  select count(*) into n from public.welcome_devices where person_id = r.id and revoked_at is null and expires_at > now();
  if n >= r.max_devices then
    select id into old from public.welcome_devices
     where person_id = r.id and revoked_at is null and expires_at > now() and last_seen < now() - interval '7 days'
     order by last_seen limit 1;
    if old is null then return json_build_object('ok', false, 'full', true); end if;
    update public.welcome_devices set revoked_at = now() where id = old;
  end if;
  tok := encode(extensions.gen_random_bytes(32), 'hex');
  insert into public.welcome_devices (person_id, token_hash, expires_at) values (r.id, public._w_tok_hash(tok), now() + interval '60 days');
  return json_build_object('ok', true, 'token', tok, 'p', public._w_profile(r));
end $$;

create or replace function public.welcome_session3(p_token text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare d public.welcome_devices;
begin
  select * into d from public.welcome_devices dv
   where dv.token_hash = public._w_tok_hash(coalesce(p_token, '')) and dv.revoked_at is null and dv.expires_at > now()
     and exists (select 1 from public.welcome_people p where p.id = dv.person_id and p.revoked_at is null);
  if not found then return json_build_object('ok', false, 'revoked', true); end if;
  update public.welcome_devices set last_seen = now(), expires_at = now() + interval '60 days' where id = d.id;
  return json_build_object('ok', true);
end $$;

create or replace function public.welcome_admin_issue3(p_code_hash text, p_name_ar text, p_name_tr text, p_gender text, p_msg_ar text, p_msg_tr text)
returns uuid language plpgsql security definer set search_path = public as $$
declare i uuid;
begin
  if coalesce(p_code_hash, '') !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  if exists (select 1 from public.welcome_people where code_hash = p_code_hash) then raise exception 'taken'; end if;
  insert into public.welcome_people (code_hash, name_ar, name_tr, gender, msg_ar, msg_tr)
  values (p_code_hash, p_name_ar, p_name_tr, p_gender, p_msg_ar, p_msg_tr) returning id into i;
  return i;
end $$;

create or replace function public.welcome_admin_delete(p_id uuid)
returns json language plpgsql security definer set search_path = public as $$
declare r public.welcome_people;
begin
  delete from public.welcome_devices where person_id = p_id;
  delete from public.welcome_people where id = p_id returning * into r;
  return json_build_object('paths', json_build_array(r.audio_ar, r.audio_tr, r.photo));
end $$;

create or replace function public.welcome_admin_devices(p_id uuid)
returns json language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('created', created_at::date, 'last_seen', last_seen::date,
         'active', revoked_at is null and expires_at > now()) order by last_seen desc), '[]'::json)
  from public.welcome_devices where person_id = p_id
$$;

create or replace function public.welcome_admin_reset_devices(p_id uuid)
returns int language plpgsql security definer set search_path = public as $$
declare n int;
begin
  update public.welcome_devices set revoked_at = now() where person_id = p_id and revoked_at is null;
  get diagnostics n = row_count; return n;
end $$;

create or replace function public.welcome_admin_set_token(p_hash text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if coalesce(p_hash, '') !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  update public.welcome_config set admin_token_hash = p_hash;
end $$;

create or replace function public.welcome_admin_pause(p_on boolean)
returns void language sql security definer set search_path = public as $$
  update public.welcome_config set paused = p_on
$$;

-- Least privilege, again for the new functions: only the server role may call them.
do $$ declare f record; begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
           where n.nspname = 'public' and (p.proname like 'welcome\_%' or p.proname like '\_w\_%') loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
