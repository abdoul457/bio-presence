begin;

create table if not exists seance_classe (
  seance_id bigint not null references seance(id) on delete cascade,
  classe text not null,
  primary key (seance_id, classe)
);

insert into seance_classe (seance_id, classe)
select id, classe
from seance
on conflict (seance_id, classe) do nothing;

alter table seance_classe enable row level security;

grant select, insert, update, delete
  on seance_classe
  to service_role;

create or replace function public.creer_seance_avec_classes(
  p_intitule text,
  p_classes text[],
  p_date_seance date,
  p_heure_debut time
)
returns bigint
language plpgsql
set search_path = public
as $$
declare
  classes_choisies text[];
  classe_principale text;
  nouvelle_seance_id bigint;
begin
  if nullif(btrim(p_intitule), '') is null then
    raise exception using
      errcode = '22023',
      message = 'L’intitulé de la séance est obligatoire.';
  end if;

  select array_agg(distinct btrim(classe) order by btrim(classe))
  into classes_choisies
  from unnest(p_classes) as choix(classe)
  where nullif(btrim(classe), '') is not null;

  if coalesce(cardinality(classes_choisies), 0) = 0 then
    raise exception using
      errcode = '22023',
      message = 'Sélectionnez au moins une classe.';
  end if;

  if exists (
    select 1
    from unnest(classes_choisies) as choix(classe)
    where not exists (
      select 1
      from etudiant
      where etudiant.classe = choix.classe
    )
  ) then
    raise exception using
      errcode = '22023',
      message = 'Une classe sélectionnée ne contient aucun étudiant.';
  end if;

  perform pg_advisory_xact_lock(
    0,
    hashtext(p_date_seance::text || ' ' || p_heure_debut::text)
  );

  if exists (
    select 1
    from seance
    join seance_classe on seance_classe.seance_id = seance.id
    where seance.date_seance = p_date_seance
      and seance.heure_debut = p_heure_debut
      and seance_classe.classe = any(classes_choisies)
  ) then
    raise exception using
      errcode = '23505',
      message = 'Une séance existe déjà pour au moins une des classes, à cette date et cette heure.';
  end if;

  classe_principale := classes_choisies[1];

  insert into seance (intitule, classe, date_seance, heure_debut)
  values (btrim(p_intitule), classe_principale, p_date_seance, p_heure_debut)
  returning id into nouvelle_seance_id;

  insert into seance_classe (seance_id, classe)
  select nouvelle_seance_id, choix.classe
  from unnest(classes_choisies) as choix(classe);

  return nouvelle_seance_id;
end;
$$;

revoke all
  on function public.creer_seance_avec_classes(text, text[], date, time)
  from public;

grant execute
  on function public.creer_seance_avec_classes(text, text[], date, time)
  to service_role;

commit;
