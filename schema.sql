create table etudiant (
  matricule text primary key,
  nom       text not null,
  prenom    text not null,
  classe    text not null
);

create table seance (
  id           bigint generated always as identity primary key,
  intitule     text not null,
  classe       text not null,
  date_seance  date not null,
  heure_debut  time not null,
  unique (classe, date_seance, heure_debut)
);

create table presence (
  id             bigint generated always as identity primary key,
  matricule      text not null references etudiant(matricule),
  seance_id      bigint not null references seance(id),
  date_pointage  date not null,
  heure          time not null,
  statut         text not null check (statut in ('Présent', 'Retard', 'Absent')),
  unique (matricule, seance_id)
);

alter table etudiant enable row level security;
alter table seance enable row level security;
alter table presence enable row level security;
