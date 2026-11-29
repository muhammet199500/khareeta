-- رموز الترحيب لمرة واحدة (Supabase)
-- الجدول لا يقرؤه الزائر مباشرة؛ الطريق الوحيد إليه الدالة claim_welcome.
-- لا أسماء ولا رموز هنا: kid مشتق من الرمز، وct هو الاسم مشفرًا بمفتاح مشتق من الرمز نفسه.

create table if not exists public.welcome_codes (
  kid      text primary key,
  iv       text not null,
  ct       text not null,
  used_at  timestamptz,
  device   text,
  tries    int not null default 0
);
alter table public.welcome_codes enable row level security;
revoke all on table public.welcome_codes from anon, authenticated;

-- محاولات برموز غير موجودة، لإبطاء من يجرّب الأرقام عشوائيًا.
create table if not exists public.welcome_misses (at timestamptz not null default now());
alter table public.welcome_misses enable row level security;
revoke all on table public.welcome_misses from anon, authenticated;

-- أول طلب للرمز يسجّله مستعملًا ويعيد الاسم المشفّر.
-- المتصفح نفسه (device) يستعيده مرة أخرى إن انقطع الاتصال أو أعاد صاحبه المحاولة.
create or replace function public.claim_welcome(p_kid text, p_dev text)
returns json language plpgsql security definer set search_path = public as $$
declare r public.welcome_codes;
begin
  if (select count(*) from public.welcome_misses where at > now() - interval '10 minutes') > 300 then
    return json_build_object('ok', false, 'busy', true);
  end if;
  update public.welcome_codes
     set used_at = coalesce(used_at, now()), device = coalesce(device, p_dev)
   where kid = p_kid and (used_at is null or device = p_dev)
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
