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

-- Failed attempts per caller address (keyed hash; no raw addresses are stored).
create table if not exists public.welcome_attempts (src text not null, at timestamptz not null default now());
create index if not exists welcome_attempts_src_at on public.welcome_attempts(src, at);
create index if not exists welcome_attempts_at on public.welcome_attempts(at);

-- Alerts the owner reads with `welcome_admin.py status` (e.g. many failures across all addresses).
create table if not exists public.welcome_alerts (at timestamptz not null default now(), kind text not null, n int);

alter table public.welcome_config enable row level security;
alter table public.welcome_people enable row level security;
alter table public.welcome_devices enable row level security;
alter table public.welcome_attempts enable row level security;
alter table public.welcome_alerts enable row level security;
revoke all on public.welcome_config, public.welcome_people, public.welcome_devices, public.welcome_attempts, public.welcome_alerts
  from public, anon, authenticated;

-- Private bucket for welcome audio and photos (no storage policies: only the server reaches it).
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('welcome', 'welcome', false, 2097152, array['audio/mpeg','image/jpeg'])
on conflict (id) do nothing;
