alter table public.profiles add column bio text not null default '' check (char_length(bio)<=100);
alter table public.comments add column parent_id bigint references public.comments(id) on delete set null;
create index comments_parent_idx on public.comments(parent_id);
create table public.social_follows (
 follower_id uuid not null references auth.users(id) on delete cascade,
 target_id uuid not null references auth.users(id) on delete cascade,
 created_at timestamptz not null default now(),
 primary key(follower_id,target_id),check(follower_id<>target_id)
);
create index social_follows_target on public.social_follows(target_id,follower_id);
alter table public.social_follows enable row level security;
revoke all on public.social_follows from public,anon,authenticated;
grant select,delete on public.social_follows to authenticated;
grant insert(follower_id,target_id) on public.social_follows to authenticated;
create policy follow_read on public.social_follows for select to authenticated using (true);
create policy follow_add on public.social_follows for insert to authenticated with check ((select auth.uid())=follower_id);
create policy follow_remove on public.social_follows for delete to authenticated using ((select auth.uid())=follower_id);
create table public.social_messages (
 id uuid primary key default gen_random_uuid(),
 sender_id uuid not null references auth.users(id) on delete cascade,
 recipient_id uuid not null references auth.users(id) on delete cascade,
 body text not null check(char_length(trim(body)) between 1 and 1000),
 created_at timestamptz not null default now(),
 check(sender_id<>recipient_id)
);
create index social_messages_sent on public.social_messages(sender_id,created_at desc);
create index social_messages_received on public.social_messages(recipient_id,created_at desc);
alter table public.social_messages enable row level security;
revoke all on public.social_messages from public,anon,authenticated;
grant select on public.social_messages to authenticated;
grant insert(sender_id,recipient_id,body) on public.social_messages to authenticated;
create policy messages_participants on public.social_messages for select to authenticated using ((select auth.uid()) in (sender_id,recipient_id));
create policy messages_mutual on public.social_messages for insert to authenticated with check (
 (select auth.uid())=sender_id and
 exists(select 1 from public.social_follows where follower_id=sender_id and target_id=recipient_id) and
 exists(select 1 from public.social_follows where follower_id=recipient_id and target_id=sender_id)
);
notify pgrst,'reload schema';
