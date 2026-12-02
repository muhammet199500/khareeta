-- رموز الترحيب لمرة واحدة (Supabase)
-- الجدول لا يقرؤه الزائر مباشرة؛ الطريق الوحيد إليه الدالة claim_welcome.
-- لا أسماء ولا رموز هنا: kid مشتق من الرمز، وct هو الاسم مشفرًا بمفتاح مشتق من الرمز نفسه.

create table if not exists public.welcome_codes (
  kid      text primary key,
  iv       text not null,
  ct       text not null,
  used_at  timestamptz,
  device   text,
  device2  text,
  tries    int not null default 0
);
alter table public.welcome_codes enable row level security;
revoke all on table public.welcome_codes from anon, authenticated;

-- محاولات برموز غير موجودة، لإبطاء من يجرّب الأرقام عشوائيًا.
create table if not exists public.welcome_misses (at timestamptz not null default now());
alter table public.welcome_misses enable row level security;
revoke all on table public.welcome_misses from anon, authenticated;

-- أول طلب للرمز يسجّله مستعملًا ويعيد الاسم المشفّر.
-- يعمل الرمز على متصفحين/جهازين (device وdevice2)، ويستعيده كلٌّ منهما متى أعاد المحاولة.
-- (في الآيفون: التطبيق المثبّت على الشاشة الرئيسية له ذاكرة منفصلة عن Safari.)
alter table public.welcome_codes add column if not exists device2 text;
create or replace function public.claim_welcome(p_kid text, p_dev text)
returns json language plpgsql security definer set search_path = public as $$
declare r public.welcome_codes;
begin
  if (select count(*) from public.welcome_misses where at > now() - interval '10 minutes') > 300 then
    return json_build_object('ok', false, 'busy', true);
  end if;
  update public.welcome_codes
     set used_at = coalesce(used_at, now()),
         device  = coalesce(device, p_dev),
         device2 = case when device is not null and device <> p_dev and device2 is null then p_dev else device2 end
   where kid = p_kid and (used_at is null or device is null or device = p_dev or device2 = p_dev or device2 is null)
   returning * into r;
  if found then
    return json_build_object('ok', true, 'iv', r.iv, 'ct', r.ct);
  end if;
  update public.welcome_codes set tries = tries + 1 where kid = p_kid;
  if found then
    return json_build_object('ok', false, 'used', true);
  end if;
  insert into public.welcome_misses default values;
  delete from public.welcome_misses where at < now() - interval '1 day';
  return json_build_object('ok', false);
end $$;

-- للإبقاء على المشروع نشطًا (الخطة المجانية توقف المشروع بعد أسبوع بلا طلبات).
create or replace function public.ping() returns int language sql stable as $$ select 1 $$;

revoke all on function public.claim_welcome(text, text) from public;
grant execute on function public.claim_welcome(text, text) to anon;
grant execute on function public.ping() to anon;

-- رسالة لمرة واحدة لمن دخل سابقًا برمزه: تظهر له عند فتح الموقع ثم لا تتكرر.
-- لا اسم هنا: النص يحمل {n} ويضع المتصفح اسم صاحبه من ذاكرته. المفتاح kid هو معرّف الرمز نفسه.
create table if not exists public.surprises (
  id         text primary key,
  kid        text not null,
  ar         jsonb not null,
  tr         jsonb,
  img        text,
  aud        jsonb,
  mk         text,        -- مفتاح تشفير صورة/صوت هذه الرسالة؛ الملفات في المستودع مشفّرة ولا مفتاح فيه
  created_at timestamptz not null default now(),
  seen_at    timestamptz
);
create index if not exists surprises_kid_idx on public.surprises (kid) where seen_at is null;
alter table public.surprises enable row level security;
revoke all on table public.surprises from anon, authenticated;

create or replace function public.get_surprise(p_kid text)
returns json language sql security definer set search_path = public as $$
  select json_build_object('id', id, 'ar', ar, 'tr', tr, 'img', img, 'aud', aud, 'mk', mk)
    from public.surprises where kid = p_kid and seen_at is null order by created_at limit 1
$$;

create or replace function public.ack_surprise(p_kid text, p_id text)
returns void language sql security definer set search_path = public as $$
  update public.surprises set seen_at = now() where kid = p_kid and id = p_id and seen_at is null
$$;

revoke all on function public.get_surprise(text) from public;
revoke all on function public.ack_surprise(text, text) from public;
grant execute on function public.get_surprise(text) to anon;
grant execute on function public.ack_surprise(text, text) to anon;
