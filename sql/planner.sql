-- 我的手帳 2027：資料表和照片空間
-- 在 Supabase 的 SQL Editor 執行一次。可重複執行，不會刪除任何內容，也不會動到荒謬樂園的資料表。

create table if not exists public.planner_docs (
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  id text not null check (id ~ '^[a-z]+(-[a-z0-9]+)*$' and length(id) <= 60),
  data jsonb not null default '{}'::jsonb check (jsonb_typeof(data) = 'object' and length(data::text) <= 300000),
  gone boolean not null default false,
  updated_at timestamptz not null default now(),
  primary key (user_id, id)
);

-- 每個帳號只讀得到、改得到自己的手帳
alter table public.planner_docs enable row level security;
drop policy if exists planner_own on public.planner_docs;
create policy planner_own on public.planner_docs for all to authenticated
  using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
revoke all on public.planner_docs from anon, authenticated;
grant select, insert, update on public.planner_docs to authenticated;

-- 只更新有改的欄位，兩台裝置寫不同欄位時不會互相蓋掉
create or replace function public.planner_save(doc text, patch jsonb, remove boolean default false)
returns timestamptz language sql security invoker set search_path = '' as $$
  insert into public.planner_docs as p (user_id, id, data, gone, updated_at)
  values (auth.uid(), doc, case when remove then '{}'::jsonb else patch end, remove, clock_timestamp())
  on conflict (user_id, id) do update
    set data = case when remove then '{}'::jsonb else p.data || excluded.data end,
        gone = remove, updated_at = clock_timestamp()
  returning updated_at;
$$;
revoke all on function public.planner_save(text, jsonb, boolean) from public, anon;
grant execute on function public.planner_save(text, jsonb, boolean) to authenticated;

-- 照片：不公開，放在以自己帳號命名的資料夾
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('planner-photos', 'planner-photos', false, 5242880, array['image/jpeg'])
on conflict (id) do nothing;
drop policy if exists planner_photos_read on storage.objects;
drop policy if exists planner_photos_add on storage.objects;
create policy planner_photos_read on storage.objects for select to authenticated
  using (bucket_id = 'planner-photos' and (storage.foldername(name))[1] = (select auth.uid())::text);
create policy planner_photos_add on storage.objects for insert to authenticated
  with check (bucket_id = 'planner-photos' and (storage.foldername(name))[1] = (select auth.uid())::text);
