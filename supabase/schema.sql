-- Kør filen i Supabase SQL Editor én gang.
create table if not exists public.questions (
  id text primary key,
  category text not null check (category in ('world','nature','science','culture','history','fun')),
  age_group text not null check (age_group in ('8-9','10-12','13-15','16+')),
  min_age integer not null check (min_age >= 8),
  difficulty integer not null check (difficulty between 1 and 3),
  question text not null,
  options jsonb not null check (jsonb_typeof(options) = 'array' and jsonb_array_length(options) = 4),
  correct_index integer not null check (correct_index between 0 and 3),
  explanation text not null,
  emoji text not null,
  created_at timestamptz not null default now()
);

create index if not exists questions_lookup_idx
  on public.questions (category, age_group, difficulty);

alter table public.questions enable row level security;

-- Appen er offentlig og kræver ikke login. Klienten må kun læse.
drop policy if exists "Public read access" on public.questions;
create policy "Public read access"
  on public.questions
  for select
  to anon, authenticated
  using (true);

-- Skriverettigheder gives ikke til browserklienten. Import bruger service role lokalt.
revoke insert, update, delete on public.questions from anon, authenticated;
grant select on public.questions to anon, authenticated;
