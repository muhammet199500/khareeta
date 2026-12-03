-- Welcome gate v3: tables. Applies on a clean project, in order 001 → 003.
-- Least privilege: RLS on, no policies, no grants to anon/authenticated. Only the server (service role) reads/writes.
create extension if not exists pgcrypto with schema extensions;

create table if not exists public.welcome_config (
  id boolean primary key default true check (id),   -- exactly one row
  admin_token_hash text,                             -- sha256 hex of the admin token (set with welcome_admin_set_token)
  paused boolean not null default false              -- emergency switch for new entries
);
insert into public.welcome_config (id) values (true) on conflict (id) do nothing;

create table if not exists public.welcome_people (
  id uuid primary key default gen_random_uuid(),
  code_hash text not null unique,                    -- keyed hash made in the edge function; the code itself is never stored
  name_ar text not null,
  name_tr text not null,
  gender text not null default 'm' check (gender in ('m','f')),
  msg_ar text, msg_tr text,
  audio_ar text, audio_tr text, photo text,          -- random object names in the private bucket
  max_devices int not null default 2 check (max_devices between 1 and 5),
  revoked_at timestamptz,
  created_at timestamptz not null default now()
);

create table if not exists public.welcome_devices (
  id uuid primary key default gen_random_uuid(),
  person_id uuid not null references public.welcome_people(id) on delete cascade,
  token_hash text not null unique,
  created_at timestamptz not null default now(),
  last_seen timestamptz not null default now(),
  expires_at timestamptz not null default now() + interval '60 days',
  revoked_at timestamptz
);
create index if not exists welcome_devices_person on public.welcome_devices(person_id);

-- Rate limit: ONE row per caller address (keyed hash; no raw addresses are stored) with its failures in the current
-- 15-minute window. Every failure is counted here, always: limiting never depends on how many rows are kept elsewhere.
create table if not exists public.welcome_rate (
  src text primary key,
  window_start timestamptz not null default now(),
  fails int not null default 0
);
create index if not exists welcome_rate_window on public.welcome_rate(window_start);

-- All failures together, in ONE row, for the owner's alert. A single row updated in place: concurrent failures queue
-- on its lock, so the count is exact and the alert is raised once per window.
create table if not exists public.welcome_global (
  id boolean primary key default true check (id),
  window_start timestamptz not null default now(),
  fails int not null default 0,
  alerted boolean not null default false
);
insert into public.welcome_global (id) values (true) on conflict (id) do nothing;

-- Alerts the owner reads with `welcome_admin.py status` (e.g. many failures across all addresses).
create table if not exists public.welcome_alerts (at timestamptz not null default now(), kind text not null, n int);

alter table public.welcome_config enable row level security;
alter table public.welcome_people enable row level security;
alter table public.welcome_devices enable row level security;
alter table public.welcome_rate enable row level security;
alter table public.welcome_global enable row level security;
alter table public.welcome_alerts enable row level security;
revoke all on public.welcome_config, public.welcome_people, public.welcome_devices, public.welcome_rate, public.welcome_global,
  public.welcome_alerts from public, anon, authenticated;

-- Private bucket for welcome audio and photos (no storage policies: only the server reaches it).
-- If a bucket with this name already exists (e.g. from an older version), it is FORCED private with these limits.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('welcome', 'welcome', false, 2097152, array['audio/mpeg','image/jpeg'])
on conflict (id) do update set public = false, file_size_limit = 2097152, allowed_mime_types = array['audio/mpeg','image/jpeg'];

-- Safety check: stop with an error (nothing is assumed) if the design is not what this file promises.
-- Matters most on a project that already had welcome_* objects from an older version.
do $$
declare bad text := '';
begin
  if exists (select 1 from storage.buckets where id = 'welcome' and public) then bad := bad || ' bucket-public;'; end if;
  if exists (select 1 from pg_policies where schemaname = 'public' and tablename like 'welcome\_%') then
    bad := bad || ' table-policies-exist;'; end if;
  if exists (select 1 from pg_policies where schemaname = 'storage' and tablename = 'objects'
             and ((coalesce(qual, '') || coalesce(with_check, '')) ~* '(welcome|bucket_id\s*(<>|!=|is\s+not|not\s+in))'
                  or (coalesce(qual, '') || coalesce(with_check, '')) !~* 'bucket_id')) then  -- no bucket filter = reaches every bucket
    bad := bad || ' storage-policy-may-reach-welcome;'; end if;
  if exists (select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace
             where n.nspname = 'public' and c.relname in ('welcome_config','welcome_people','welcome_devices','welcome_rate','welcome_global','welcome_alerts')
               and not c.relrowsecurity) then bad := bad || ' rls-off;'; end if;
  if exists (select 1 from pg_class c join pg_namespace n on n.oid = c.relnamespace, unnest(array['anon','authenticated']) as ro(r)
             where n.nspname = 'public' and c.relkind = 'r' and c.relname like 'welcome\_%'
               and has_table_privilege(ro.r, c.oid, 'select,insert,update,delete')) then
    bad := bad || ' table-open-to-public-roles;'; end if;
  if (select count(*) from information_schema.columns where table_schema = 'public' and (table_name, column_name) in
      (('welcome_config','admin_token_hash'),('welcome_config','paused'),('welcome_people','code_hash'),('welcome_people','max_devices'),
       ('welcome_people','audio_ar'),('welcome_people','audio_tr'),('welcome_people','photo'),('welcome_devices','token_hash'),
       ('welcome_devices','expires_at'),('welcome_devices','last_seen'),('welcome_rate','src'),('welcome_rate','fails'),
       ('welcome_global','fails'),('welcome_global','alerted'),('welcome_alerts','kind'))) <> 15 then
    bad := bad || ' columns-missing (an older welcome_* table with another shape?);'; end if;
  if bad <> '' then raise exception 'welcome v3 schema check failed:%', bad; end if;
end $$;
