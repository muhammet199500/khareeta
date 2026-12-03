-- Welcome gate v3: server functions. Only the service role (the edge functions) may call them.

-- Clean-up of the v2 test version, harmless on a clean project.
drop function if exists public.welcome_claim(text, text, text);
drop function if exists public.welcome_session(text);
drop function if exists public.welcome_admin_issue(text, text, text, text, text);
drop function if exists public._w_hash(text);
drop function if exists public._w_norm(text);
drop function if exists public._w_new_code();
alter table public.welcome_config drop column if exists pepper;
alter table public.welcome_config add column if not exists paused boolean not null default false;
alter table public.welcome_devices alter column expires_at set default now() + interval '60 days';

-- Entry with a personal code. Code and caller address arrive already keyed-hashed by the edge function.
--  * only failed attempts count; 10 failures per address in a 15-minute window → limited; one lock per address stops bursts;
--    every failure is counted in welcome_rate (one row per address), so limiting never depends on a storage cap;
--  * 300 failures across all addresses in a 15-minute window → one alert row, raised exactly once (single locked counter row);
--    no global lock-out, so nobody can shut everyone out;
--  * the same device asking again keeps its session; when all device slots are full, a device unseen for 7+ days
--    is replaced (Safari clears site data after 7 days without a visit);
--  * the person's row is locked during a claim, so two devices claiming at the same moment cannot pass the device limit;
--  * address rows older than 1 hour are removed as failures come in: own row first, then at most 200 old rows that no
--    other claim holds, then the global counter — so clean-up never blocks or deadlocks a claim (tested 2026-12-03,
--    including simultaneous failures from addresses whose rows were already old).
create or replace function public.welcome_claim3(p_code_hash text, p_src text, p_token text)
returns json language plpgsql security definer set search_path = public, extensions as $$
declare n int; g int; al boolean; ws timestamptz; r public.welcome_people; d public.welcome_devices; tok text; old uuid;
begin
  if (select paused from public.welcome_config) then return json_build_object('ok', false, 'busy', true); end if;
  if coalesce(p_code_hash, '') !~ '^[0-9a-f]{64}$' or coalesce(p_src, '') !~ '^[0-9a-f]{64}$' then
    return json_build_object('ok', false);
  end if;
  perform pg_advisory_xact_lock(hashtext(p_src));
  select fails, window_start into n, ws from public.welcome_rate where src = p_src;
  if found and ws > now() - interval '15 minutes' and n >= 10 then return json_build_object('ok', false, 'limited', true); end if;
  select * into r from public.welcome_people where code_hash = p_code_hash and revoked_at is null for update;  -- one claim per person at a time
  if not found then
    insert into public.welcome_rate as w (src, window_start, fails) values (p_src, now(), 1)
    on conflict (src) do update set
      fails = case when w.window_start > now() - interval '15 minutes' then w.fails + 1 else 1 end,
      window_start = case when w.window_start > now() - interval '15 minutes' then w.window_start else now() end;
    -- Order matters (no claim can wait on another in a cycle): 1) this address's own row first; 2) clean-up of rows
    -- older than 1 hour — a bounded batch that SKIPS rows any other claim holds, so it never waits; 3) the global
    -- counter last. A claim never deletes another address's row that is in use, and never waits while holding the counter.
    delete from public.welcome_rate where src in (
      select src from public.welcome_rate where window_start < now() - interval '1 hour'
      order by window_start limit 200 for update skip locked);
    update public.welcome_global set
      fails = case when window_start > now() - interval '15 minutes' then fails + 1 else 1 end,
      alerted = case when window_start > now() - interval '15 minutes' then alerted else false end,
      window_start = case when window_start > now() - interval '15 minutes' then window_start else now() end
    where id returning fails, alerted into g, al;
    if g >= 300 and not al then
      update public.welcome_global set alerted = true where id;   -- still holding the row lock: no second alert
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

-- Session check on each visit: answers only valid / revoked (no name, no media).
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

-- ---------- admin (called only by the welcome-admin edge function) ----------
create or replace function public.welcome_admin_check(p_token text)
returns boolean language sql stable security definer set search_path = public, extensions as $$
  select coalesce(length(p_token) >= 32 and (select admin_token_hash from public.welcome_config) = public._w_tok_hash(p_token), false)
$$;

create or replace function public.welcome_admin_set_token(p_hash text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if coalesce(p_hash, '') !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  update public.welcome_config set admin_token_hash = p_hash where true;   -- one row; the API refuses UPDATE without WHERE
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

-- Remove a person completely; returns the object names so the edge function deletes the files too.
create or replace function public.welcome_admin_delete(p_id uuid)
returns json language plpgsql security definer set search_path = public as $$
declare r public.welcome_people;
begin
  delete from public.welcome_devices where person_id = p_id;
  delete from public.welcome_people where id = p_id returning * into r;
  return json_build_object('found', r.id is not null, 'paths', json_build_array(r.audio_ar, r.audio_tr, r.photo));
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

create or replace function public.welcome_admin_pause(p_on boolean)
returns void language sql security definer set search_path = public as $$
  update public.welcome_config set paused = p_on where true
$$;

-- The owner's list: who exists, their ids (needed for revoke/delete), and how many active devices. No codes.
create or replace function public.welcome_admin_list()
returns json language sql stable security definer set search_path = public as $$
  select coalesce(json_agg(json_build_object('id', p.id, 'name_ar', p.name_ar, 'name_tr', p.name_tr,
         'created', p.created_at::date, 'revoked', p.revoked_at is not null,
         'devices', (select count(*) from public.welcome_devices d where d.person_id = p.id and d.revoked_at is null and d.expires_at > now()))
         order by p.created_at), '[]'::json)
  from public.welcome_people p
$$;

create or replace function public.welcome_admin_status()
returns json language sql stable security definer set search_path = public as $$
  select json_build_object(
    'paused', (select paused from public.welcome_config),
    'people', (select count(*) from public.welcome_people where revoked_at is null),
    'revoked', (select count(*) from public.welcome_people where revoked_at is not null),
    'failures_15min', (select case when window_start > now() - interval '15 minutes' then fails else 0 end from public.welcome_global),
    'limited_addresses', (select count(*) from public.welcome_rate where window_start > now() - interval '15 minutes' and fails >= 10),
    'alerts_7days', (select coalesce(json_agg(json_build_object('at', at, 'kind', kind, 'n', n) order by at desc), '[]'::json)
                     from public.welcome_alerts where at > now() - interval '7 days'))
$$;

-- Least privilege for every welcome function.
do $$ declare f record; begin
  for f in select p.oid::regprocedure as sig from pg_proc p join pg_namespace n on n.oid = p.pronamespace
           where n.nspname = 'public' and (p.proname like 'welcome\_%' or p.proname like '\_w\_%') loop
    execute format('revoke all on function %s from public, anon, authenticated', f.sig);
    execute format('grant execute on function %s to service_role', f.sig);
  end loop;
end $$;
