-- Run once in a NEW Supabase project SQL editor.
create table public.halo_admins(user_id uuid primary key references auth.users(id));
alter table public.halo_admins enable row level security;
create function public.halo_is_admin() returns boolean language sql stable security definer set search_path=public as $$ select exists(select 1 from public.halo_admins where user_id=auth.uid()) $$;
revoke all on function public.halo_is_admin() from public;
grant execute on function public.halo_is_admin() to authenticated;
create table public.halo_offerings(id text primary key, questions_open boolean not null default true);
insert into public.halo_offerings values('halo-2027',true);
alter table public.halo_offerings enable row level security;
create policy offering_read on public.halo_offerings for select to authenticated using(true);
create policy offering_admin on public.halo_offerings for update to authenticated using(public.halo_is_admin()) with check(public.halo_is_admin());
create table public.halo_questions(
 id uuid primary key default gen_random_uuid(), offering text not null references public.halo_offerings(id),
 owner uuid not null default auth.uid() references auth.users(id), topic text not null check(length(topic) between 1 and 120),
 question text not null check(length(question) between 1 and 2000), answer text not null default '' check(length(answer)<=4000),
 status text not null default 'unanswered' check(status in ('unanswered','in progress','resolved')),
 created_at timestamptz not null default now());
alter table public.halo_questions enable row level security;
create policy question_read on public.halo_questions for select to authenticated using(owner=auth.uid() or public.halo_is_admin());
create policy question_insert on public.halo_questions for insert to authenticated with check(owner=auth.uid() and answer='' and status='unanswered' and exists(select 1 from public.halo_offerings where id=offering and questions_open));
create policy question_update on public.halo_questions for update to authenticated using(public.halo_is_admin()) with check(public.halo_is_admin());
create table public.halo_announcements(id uuid primary key default gen_random_uuid(), offering text not null references public.halo_offerings(id), message text not null check(length(message) between 1 and 2000), created_at timestamptz not null default now());
alter table public.halo_announcements enable row level security;
create policy announcement_read on public.halo_announcements for select to authenticated using(true);
create policy announcement_insert on public.halo_announcements for insert to authenticated with check(public.halo_is_admin());
grant select on public.halo_offerings to authenticated;
grant update(questions_open) on public.halo_offerings to authenticated;
grant select,insert on public.halo_questions to authenticated;
grant update(answer,status) on public.halo_questions to authenticated;
grant select,insert on public.halo_announcements to authenticated;
-- After creating your admin user in Authentication > Users, run:
-- insert into public.halo_admins(user_id) values ('YOUR-ADMIN-USER-UUID');
