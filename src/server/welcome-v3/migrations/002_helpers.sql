-- Welcome gate v3: helpers.
-- Device session tokens and the admin token are random 32-byte values; a plain SHA-256 is enough for them.
-- (Codes are different: short, so they are hashed in the edge function with a secret kept outside the database.)
create or replace function public._w_tok_hash(p text)
returns text language sql immutable set search_path = public, extensions as $$
  select encode(extensions.digest(convert_to(p, 'UTF8'), 'sha256'), 'hex')
$$;

-- What a successful entry returns to the browser: name, gender, personal message, and private object names
-- (the edge function turns object names into 60-second signed links).
create or replace function public._w_profile(r public.welcome_people)
returns json language sql stable set search_path = public as $$
  select json_build_object('name', json_build_object('ar', r.name_ar, 'tr', r.name_tr), 'g', r.gender,
    'm', case when r.msg_ar is null and r.msg_tr is null then null else json_build_object('ar', r.msg_ar, 'tr', r.msg_tr) end,
    'audio', json_build_object('ar', r.audio_ar, 'tr', r.audio_tr), 'photo', r.photo)
$$;
