-- Admin requests must come through the Cloudflare Worker on the panel's own address (behind Cloudflare Access).
-- The Worker adds a secret header; the function accepts a request only if that secret matches the hash kept here.
-- No hash set = every panel request is refused (fails closed). This is IN ADDITION to every existing check
-- (Supabase sign-in, TOTP/aal2 with the pinned authenticator, allow-list, idle limit, step-up, audit) — none is relaxed.
-- TEST project first.
alter table public.welcome_config add column if not exists panel_proxy_hash text;

-- Owner only (SQL editor): makes a new secret, keeps only its hash, and shows the secret ONCE to put in the Worker.
-- Running it again replaces the secret (the old Worker secret stops working at once).
create or replace function public.welcome_panel_set_proxy_secret()
returns text language plpgsql security definer set search_path = '' as $$
declare s text := encode(extensions.gen_random_bytes(32), 'hex');
begin
  update public.welcome_config set panel_proxy_hash = encode(extensions.digest(s, 'sha256'), 'hex');
  insert into public.welcome_audit(actor, action, target, ok, detail) values (null, 'proxy_secret_rotated', null, true, '{}');
  return s;
end $$;

create or replace function public.welcome_panel_proxy_ok(p_secret text)
returns boolean language sql stable security definer set search_path = '' as $$
  select coalesce(length(p_secret) = 64
     and (select panel_proxy_hash from public.welcome_config) is not null
     and (select panel_proxy_hash from public.welcome_config) = encode(extensions.digest(p_secret, 'sha256'), 'hex'), false);
$$;

revoke all on function public.welcome_panel_set_proxy_secret() from public, anon, authenticated, service_role;
revoke all on function public.welcome_panel_proxy_ok(text) from public, anon, authenticated;
grant execute on function public.welcome_panel_proxy_ok(text) to service_role;
