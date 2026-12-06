create table empreinte (
  id_modele integer primary key,
  matricule text not null references etudiant(matricule)
);

create table evenement_pointage (
  id        bigint generated always as identity primary key,
  lu_le     timestamptz not null default now(),
  source    text not null check (source in ('empreinte','qr','manuel')),
  matricule text references etudiant(matricule),
  resultat  text not null check (resultat in ('accepte','inconnu','deja_pointe','refuse')),
  message   text not null
);

alter table presence
  add column source text not null default 'manuel'
  check (source in ('empreinte','qr','manuel'));

alter table empreinte enable row level security;
alter table evenement_pointage enable row level security;

grant select, insert, update, delete
  on etudiant, seance, presence, empreinte, evenement_pointage
  to service_role;
