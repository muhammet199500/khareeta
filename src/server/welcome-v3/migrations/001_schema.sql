create extension if not exists pgcrypto with schema extensions;

-- Server-only settings: the admin token hash never leaves the database.
-- (The pepper column is from v2 and is unused in v3: codes are hashed in the function with a key kept outside the database.)
create table public.welcome_config (
  id boolean primary key default true check (id),
  pepper bytea not null default extensions.gen_random_bytes(32),
  admin_token_hash text
);
insert into public.welcome_config default values;

create table public.welcome_people (
  id uuid primary key default gen_random_uuid(),
  code_hash text not null unique,
  name_ar text not null,
  name_tr text not null,
  gender text not null default 'm' check (gender in ('m','f')),
  msg_ar text, msg_tr text,
  audio_ar text, audio_tr text, photo text,
  max_devices int not null default 2 check (max_devices between 1 and 5),
  revoked_at timestamptz,
  created_at timestamptz not null default now()
);

create table public.welcome_devices (
  id uuid primary key default gen_random_uuid(),
  person_id uuid not null references public.welcome_people(id) on delete cascade,
  token_hash text not null unique,
  created_at timestamptz not null default now(),
  last_seen timestamptz not null default now(),
  expires_at timestamptz not null default now() + interval '180 days',
  revoked_at timestamptz
);
create index on public.welcome_devices(person_id);

-- Failed attempts per source (hashed; no raw addresses are stored).
create table public.welcome_attempts (
  src text not null,
  at timestamptz not null default now()
);
create index on public.welcome_attempts(src, at);

-- Least privilege: RLS on, no policies, no grants to anon/authenticated. Only the server (service role) reads/writes.
alter table public.welcome_config enable row level security;
alter table public.welcome_people enable row level security;
alter table public.welcome_devices enable row level security;
alter table public.welcome_attempts enable row level security;
revoke all on public.welcome_config, public.welcome_people, public.welcome_devices, public.welcome_attempts from anon, authenticated;

-- Private bucket for welcome audio and photos.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('welcome', 'welcome', false, 2097152, array['audio/mpeg','image/jpeg']);
