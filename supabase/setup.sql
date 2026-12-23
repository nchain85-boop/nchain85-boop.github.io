-- Portfolio database setup. Paste all of this into Supabase -> SQL Editor -> New query -> Run.
-- Safe to run more than once.

-- ---------- Tables ----------
create table if not exists public.projects (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
  title text not null,
  summary text not null default '',
  description text not null default '',
  category text not null default '',
  live_url text not null check (live_url ~* '^https://'),
  embed_enabled boolean not null default true,
  published boolean not null default false,
  sort_order integer not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Added later: which home page filter a project appears under (ids are in js/lib/categories.js)
alter table public.projects add column if not exists category text not null default '';

create table if not exists public.project_screenshots (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references public.projects(id) on delete cascade,
  path text not null,
  alt text not null default '',
  sort_order integer not null default 0
);
create index if not exists project_screenshots_project_id_idx on public.project_screenshots(project_id);

create table if not exists public.site_settings (
  id integer primary key check (id = 1),
  display_name text not null default '',
  headline text not null default '',
  intro text not null default '',
  bio text not null default '',
  skills text[] not null default '{}',
  contact_email text not null default ''
);
insert into public.site_settings (id, display_name, headline, intro)
values (1, 'Nigel', E'Websites\nthat move.', 'I design and build fast, polished websites and web apps.')
on conflict (id) do nothing;

create table if not exists public.admins (
  user_id uuid primary key references auth.users(id) on delete cascade
);

-- ---------- updated_at ----------
create or replace function public.touch_updated_at()
returns trigger language plpgsql set search_path = '' as $$
begin
  new.updated_at := now();
  return new;
end $$;

drop trigger if exists projects_touch_updated_at on public.projects;
create trigger projects_touch_updated_at before update on public.projects
for each row execute function public.touch_updated_at();

-- ---------- Who is an admin ----------
create or replace function public.is_admin()
returns boolean language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.admins where user_id = (select auth.uid()));
$$;
revoke all on function public.is_admin() from public;
grant execute on function public.is_admin() to anon, authenticated;

-- ---------- Table privileges (row level security narrows these further) ----------
revoke all on public.projects, public.project_screenshots, public.site_settings from anon, authenticated;
grant select on public.projects, public.project_screenshots, public.site_settings to anon, authenticated;
grant insert, update, delete on public.projects, public.project_screenshots to authenticated;
grant update on public.site_settings to authenticated;
revoke all on public.admins from anon, authenticated;

-- ---------- Row level security ----------
alter table public.projects enable row level security;
alter table public.project_screenshots enable row level security;
alter table public.site_settings enable row level security;
alter table public.admins enable row level security;  -- no policies: unreadable from the browser

drop policy if exists "read published projects" on public.projects;
create policy "read published projects" on public.projects
  for select to anon, authenticated using (published or (select public.is_admin()));

drop policy if exists "admins insert projects" on public.projects;
create policy "admins insert projects" on public.projects
  for insert to authenticated with check ((select public.is_admin()));

drop policy if exists "admins update projects" on public.projects;
create policy "admins update projects" on public.projects
  for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));

drop policy if exists "admins delete projects" on public.projects;
create policy "admins delete projects" on public.projects
  for delete to authenticated using ((select public.is_admin()));

drop policy if exists "read screenshots of published projects" on public.project_screenshots;
create policy "read screenshots of published projects" on public.project_screenshots
  for select to anon, authenticated using (
    (select public.is_admin())
    or exists (select 1 from public.projects p where p.id = project_id and p.published)
  );

drop policy if exists "admins insert screenshots" on public.project_screenshots;
create policy "admins insert screenshots" on public.project_screenshots
  for insert to authenticated with check ((select public.is_admin()));

drop policy if exists "admins update screenshots" on public.project_screenshots;
create policy "admins update screenshots" on public.project_screenshots
  for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));

drop policy if exists "admins delete screenshots" on public.project_screenshots;
create policy "admins delete screenshots" on public.project_screenshots
  for delete to authenticated using ((select public.is_admin()));

drop policy if exists "read site settings" on public.site_settings;
create policy "read site settings" on public.site_settings
  for select to anon, authenticated using (true);

drop policy if exists "admins update site settings" on public.site_settings;
create policy "admins update site settings" on public.site_settings
  for update to authenticated using ((select public.is_admin())) with check ((select public.is_admin()));

-- ---------- Screenshot storage ----------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('screenshots', 'screenshots', true, 5242880, array['image/webp', 'image/png', 'image/jpeg'])
on conflict (id) do update
  set public = excluded.public,
      file_size_limit = excluded.file_size_limit,
      allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "admins upload screenshots" on storage.objects;
create policy "admins upload screenshots" on storage.objects
  for insert to authenticated with check (bucket_id = 'screenshots' and (select public.is_admin()));

drop policy if exists "admins update screenshot files" on storage.objects;
create policy "admins update screenshot files" on storage.objects
  for update to authenticated using (bucket_id = 'screenshots' and (select public.is_admin()));

drop policy if exists "admins delete screenshot files" on storage.objects;
create policy "admins delete screenshot files" on storage.objects
  for delete to authenticated using (bucket_id = 'screenshots' and (select public.is_admin()));
