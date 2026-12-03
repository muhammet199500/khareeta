-- Found in testing (2026-12-03): pause and set_token failed through the API, because
-- an UPDATE without a WHERE clause is refused there. welcome_config holds one row; say so explicitly.
create or replace function public.welcome_admin_set_token(p_hash text)
returns void language plpgsql security definer set search_path = public as $$
begin
  if coalesce(p_hash, '') !~ '^[0-9a-f]{64}$' then raise exception 'bad hash'; end if;
  update public.welcome_config set admin_token_hash = p_hash where true;
end $$;

create or replace function public.welcome_admin_pause(p_on boolean)
returns void language sql security definer set search_path = public as $$
  update public.welcome_config set paused = p_on where true
$$;

revoke all on function public.welcome_admin_set_token(text) from public, anon, authenticated;
revoke all on function public.welcome_admin_pause(boolean) from public, anon, authenticated;
grant execute on function public.welcome_admin_set_token(text) to service_role;
grant execute on function public.welcome_admin_pause(boolean) to service_role;
