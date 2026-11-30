-- NakedPak document hub. Applies only new hub tables and a private storage bucket.
-- Run through a reviewed migration; the owner key is provisioned separately as a hash.
create table if not exists public.nkdpk_hub_documents (
  id uuid primary key default gen_random_uuid(),
  path text not null unique,
  filename text not null check (length(filename) between 1 and 180),
  title text not null check (length(title) between 1 and 200),
  extension text not null check (extension in ('pdf','html','htm','ppt','pptx','ppsx','potx','odp','key')),
  mime text not null,
  size bigint not null check (size between 12 and 52428800),
  sha256 text unique check (sha256 ~ '^[0-9a-f]{64}$'),
  version text not null default '' check (length(version) <= 80),
  source_date date,
  notes text not null default '' check (length(notes) <= 4000),
  status text not null default 'pending' check (status in ('pending','active','archived')),
  created_at timestamptz not null default now(),
  completed_at timestamptz,
  archived_at timestamptz,
  replaces_id uuid references public.nkdpk_hub_documents(id),
  check (status <> 'active' or (sha256 is not null and completed_at is not null)),
  check (status <> 'archived' or archived_at is not null)
);
create index if not exists nkdpk_hub_documents_active_date on public.nkdpk_hub_documents(created_at desc) where status = 'active';
alter table public.nkdpk_hub_documents enable row level security;
revoke all on public.nkdpk_hub_documents from public, anon, authenticated;
revoke all on public.nkdpk_hub_documents from service_role;
grant select, insert, update on public.nkdpk_hub_documents to service_role;

create or replace function public.nkdpk_hub_guard_update() returns trigger
language plpgsql security invoker set search_path = public, pg_temp as $$
begin
  if old.status = 'archived' then
    raise exception 'Archived documents are immutable';
  end if;
  if new.id <> old.id or new.path <> old.path or new.filename <> old.filename
    or new.extension <> old.extension or new.mime <> old.mime or new.size <> old.size
    or new.title <> old.title or new.version <> old.version or new.notes <> old.notes
    or new.source_date is distinct from old.source_date
    or new.replaces_id is distinct from old.replaces_id or new.created_at <> old.created_at then
    raise exception 'Upload a new version instead of replacing document metadata';
  end if;
  if old.status = 'active' and (new.status <> 'archived' or new.sha256 is distinct from old.sha256 or new.completed_at is distinct from old.completed_at) then
    raise exception 'Published originals cannot be replaced';
  end if;
  return new;
end;
$$;
revoke all on function public.nkdpk_hub_guard_update() from public, anon, authenticated;
grant execute on function public.nkdpk_hub_guard_update() to service_role;
drop trigger if exists nkdpk_hub_documents_guard on public.nkdpk_hub_documents;
create trigger nkdpk_hub_documents_guard before update on public.nkdpk_hub_documents
for each row execute function public.nkdpk_hub_guard_update();

create table if not exists public.nkdpk_hub_secrets (
  id text primary key check (id = 'owner'),
  key_hash text not null check (key_hash ~ '^[0-9a-f]{64}$')
);
create table if not exists public.nkdpk_hub_sessions (
  token_hash text primary key check (token_hash ~ '^[0-9a-f]{64}$'),
  expires_at timestamptz not null
);
create table if not exists public.nkdpk_hub_auth_attempts (
  fingerprint text primary key check (fingerprint ~ '^[0-9a-f]{64}$'),
  attempts integer not null default 0,
  window_start timestamptz not null default now()
);
alter table public.nkdpk_hub_secrets enable row level security;
alter table public.nkdpk_hub_sessions enable row level security;
alter table public.nkdpk_hub_auth_attempts enable row level security;
revoke all on public.nkdpk_hub_secrets, public.nkdpk_hub_sessions, public.nkdpk_hub_auth_attempts from public, anon, authenticated;
grant select, insert, update, delete on public.nkdpk_hub_secrets, public.nkdpk_hub_sessions, public.nkdpk_hub_auth_attempts to service_role;

create or replace function public.nkdpk_hub_unlock(p_key_hash text, p_fingerprint text, p_token_hash text)
returns text language plpgsql security invoker set search_path = public, pg_temp as $$
declare attempt_row public.nkdpk_hub_auth_attempts; expected text;
begin
  if p_key_hash !~ '^[0-9a-f]{64}$' or p_token_hash !~ '^[0-9a-f]{64}$' or p_fingerprint !~ '^[0-9a-f]{64}$' then return 'invalid'; end if;
  perform pg_advisory_xact_lock(hashtextextended('nkdpk-hub:' || p_fingerprint, 0));
  insert into public.nkdpk_hub_auth_attempts(fingerprint) values(p_fingerprint) on conflict do nothing;
  select * into attempt_row from public.nkdpk_hub_auth_attempts where fingerprint = p_fingerprint for update;
  if attempt_row.window_start < now() - interval '5 minutes' then
    update public.nkdpk_hub_auth_attempts set attempts = 0, window_start = now() where fingerprint = p_fingerprint;
    attempt_row.attempts := 0;
  end if;
  if attempt_row.attempts >= 10 then return 'rate_limited'; end if;
  update public.nkdpk_hub_auth_attempts set attempts = attempts + 1 where fingerprint = p_fingerprint;
  select key_hash into expected from public.nkdpk_hub_secrets where id = 'owner';
  if expected is null or expected <> p_key_hash then return 'invalid'; end if;
  delete from public.nkdpk_hub_sessions where expires_at <= now();
  delete from public.nkdpk_hub_auth_attempts where window_start < now() - interval '1 day';
  insert into public.nkdpk_hub_sessions(token_hash, expires_at) values(p_token_hash, now() + interval '12 hours');
  return 'ok';
end;
$$;
revoke all on function public.nkdpk_hub_unlock(text,text,text) from public, anon, authenticated;
grant execute on function public.nkdpk_hub_unlock(text,text,text) to service_role;

insert into storage.buckets(id, name, public, file_size_limit, allowed_mime_types)
values ('nkdpk-hub', 'nkdpk-hub', false, 52428800, array[
  'application/pdf','text/html','application/vnd.ms-powerpoint',
  'application/vnd.openxmlformats-officedocument.presentationml.presentation',
  'application/vnd.openxmlformats-officedocument.presentationml.slideshow',
  'application/vnd.openxmlformats-officedocument.presentationml.template',
  'application/vnd.oasis.opendocument.presentation','application/vnd.apple.keynote'
]) on conflict(id) do update set public = false, file_size_limit = excluded.file_size_limit,
  allowed_mime_types = excluded.allowed_mime_types;
-- No anonymous/authenticated storage policies: signed upload links and the checked
-- file endpoint are the only browser access paths. The originals remain private.
