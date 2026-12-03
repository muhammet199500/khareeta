-- Advisor (2026-12-03): pin the search path of the two helper functions that lacked it.
alter function public._w_profile(public.welcome_people) set search_path = public;
alter function public._w_norm(text) set search_path = public;
