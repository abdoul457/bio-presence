from datetime import date, datetime, time, timedelta

import httpx
import pandas as pd
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client
from pointage import maintenant
from regles import calculer_taux_presence, generer_csv, statut_sans_pointage
from seance import indexer_classes_par_seance
from style import STYLES_STATUTS


STATUTS = ["Présent", "Retard", "Absent"]
COLONNES_CSV = [
    "Matricule",
    "Nom",
    "Prénom",
    "Classe",
    "Séance",
    "Date séance",
    "Heure séance",
    "Date pointage",
    "Heure pointage",
    "Statut",
]

st.caption("SUIVI DES PRÉSENCES")
st.title("Tableau de bord")
st.caption(
    "Bienvenue dans votre espace responsable. "
    "Retrouvez ici le suivi des présences et les actions courantes."
)

with st.container(border=True):
    st.subheader("Accès rapides")
    col_seances, col_etudiants, col_pointage = st.columns(3)
    with col_seances:
        st.page_link(
            "vues/seances.py",
            label="Créer une séance",
            icon=":material/event_available:",
            width="stretch",
        )
        st.caption("Planifier une séance pour une ou plusieurs classes.")
    with col_etudiants:
        st.page_link(
            "vues/etudiants.py",
            label="Gérer les étudiants",
            icon=":material/group:",
            width="stretch",
        )
        st.caption("Ajouter un étudiant ou consulter sa fiche.")
    with col_pointage:
        st.page_link(
            "vues/pointage.py",
            label="Ouvrir le pointage",
            icon=":material/fingerprint:",
            width="stretch",
        )
        st.caption("Consulter les passages récents.")

message = st.session_state.pop("message_tableau", None)
if message:
    st.success(message)

try:
    client = obtenir_client()
    seances = (
        client.table("seance")
        .select("id,intitule,classe,date_seance,heure_debut")
        .order("date_seance", desc=True)
        .order("heure_debut")
        .execute()
        .data
    )
    associations_seances = (
        client.table("seance_classe")
        .select("seance_id,classe")
        .execute()
        .data
    )
    etudiants = (
        client.table("etudiant")
        .select("matricule,nom,prenom,classe")
        .execute()
        .data
    )
    presences = (
        client.table("presence")
        .select("id,matricule,seance_id,date_pointage,heure,statut")
        .execute()
        .data
    )
except (APIError, httpx.HTTPError, RuntimeError, ValueError) as exc:
    if isinstance(exc, APIError) and "seance_classe" in str(exc).casefold():
        st.error(
            "La prise en charge des séances multi-classes n'est pas configurée. "
            "Exécutez schema_seance_classes.sql dans Supabase."
        )
    else:
        st.error(
            "Impossible de charger le tableau de bord depuis Supabase. "
            f"Erreur : {type(exc).__name__}."
        )
    st.stop()

classes_par_seance = indexer_classes_par_seance(associations_seances)

if not seances:
    st.info("Aucune séance n'est enregistrée.")
    st.stop()

with st.container(border=True):
    st.subheader("Séance à consulter")
    seances_par_libelle = {
        (
            f'{seance["intitule"]} — '
            f'{", ".join(sorted(classes_par_seance.get(seance["id"], {seance["classe"]})))} '
            f'— {seance["date_seance"]} à {str(seance["heure_debut"])[:5]}'
        ): seance
        for seance in seances
    }
    libelle_seance = st.selectbox(
        "Séance",
        options=list(seances_par_libelle),
    )
    seance = seances_par_libelle[libelle_seance]

date_seance = date.fromisoformat(str(seance["date_seance"]))
heure_debut = time.fromisoformat(str(seance["heure_debut"]))
debut = datetime.combine(date_seance, heure_debut)
fin_delai = debut + timedelta(minutes=60)
instant = maintenant()
maintenant_sans_fuseau = instant.replace(tzinfo=None)
classes_seance = classes_par_seance.get(seance["id"], {seance["classe"]})

inscrits = sorted(
    (etudiant for etudiant in etudiants if etudiant["classe"] in classes_seance),
    key=lambda etudiant: (etudiant["nom"], etudiant["prenom"]),
)
presences_seance = [
    presence for presence in presences if presence["seance_id"] == seance["id"]
]
presence_par_matricule = {
    presence["matricule"]: presence for presence in presences_seance
}

lignes_par_statut = {
    "Présent": [],
    "Retard": [],
    "Absent": [],
    "Non pointé": [],
}
lignes_csv = []

for etudiant in inscrits:
    presence = presence_par_matricule.get(etudiant["matricule"])
    if presence:
        statut = presence["statut"]
        heure_pointage = str(presence["heure"])[:5]
        date_pointage = str(presence["date_pointage"])
    else:
        statut = statut_sans_pointage(fin_delai, maintenant_sans_fuseau)
        heure_pointage = ""
        date_pointage = ""

    ligne = {
        "Matricule": etudiant["matricule"],
        "Nom": etudiant["nom"],
        "Prénom": etudiant["prenom"],
        "Classe": etudiant["classe"],
        "Date": date_seance.isoformat(),
        "Heure": heure_pointage,
        "Statut": statut,
    }
    lignes_par_statut[statut].append(ligne)
    lignes_csv.append(
        {
            "Matricule": etudiant["matricule"],
            "Nom": etudiant["nom"],
            "Prénom": etudiant["prenom"],
            "Classe": etudiant["classe"],
            "Séance": seance["intitule"],
            "Date séance": date_seance.isoformat(),
            "Heure séance": str(seance["heure_debut"])[:5],
            "Date pointage": date_pointage,
            "Heure pointage": heure_pointage,
            "Statut": statut,
        }
    )

nombre_presents = len(lignes_par_statut["Présent"])
nombre_retards = len(lignes_par_statut["Retard"])
nombre_absents = len(lignes_par_statut["Absent"])
taux = calculer_taux_presence(
    nombre_presents,
    nombre_retards,
    len(inscrits),
)

with st.container(border=True):
    st.subheader("Statistiques de la séance")
    st.caption("Les indicateurs correspondent à la séance sélectionnée.")
    col_inscrits, col_presents, col_retards, col_absents, col_taux = st.columns(5)
    col_inscrits.metric("Effectif attendu", len(inscrits))
    col_presents.metric("Présents", nombre_presents)
    col_retards.metric("Retards", nombre_retards)
    col_absents.metric("Absents", nombre_absents)
    col_taux.metric("Taux de présence", f"{taux:.1f} %")
    col_taux.progress(taux / 100)

with st.container(border=True):
    st.subheader("Exporter les présences")
    st.download_button(
        "Télécharger le CSV",
        data=generer_csv(lignes_csv, COLONNES_CSV),
        file_name="presences_seance.csv",
        mime="text/csv",
    )

with st.container(border=True):
    st.subheader("Correction d'un statut")
    if presences_seance:
        presences_par_libelle = {
            (
                f'{presence["matricule"]} — '
                f'{presence_par_matricule[presence["matricule"]]["statut"]}'
            ): presence
            for presence in presences_seance
        }
        with st.form("formulaire_correction_statut"):
            libelle_presence = st.selectbox(
                "Présence à corriger",
                options=list(presences_par_libelle),
            )
            nouveau_statut = st.selectbox(
                "Nouveau statut",
                options=STATUTS,
            )
            corriger = st.form_submit_button(
                "Corriger le statut",
                type="primary",
            )

        if corriger:
            presence_a_corriger = presences_par_libelle[libelle_presence]
            try:
                client.table("presence").update(
                    {"statut": nouveau_statut}
                ).eq("id", presence_a_corriger["id"]).execute()
            except (APIError, httpx.HTTPError) as exc:
                st.error(
                    "Impossible de corriger le statut. "
                    f"Erreur : {type(exc).__name__}."
                )
            else:
                st.session_state["message_tableau"] = "Le statut a été corrigé."
                st.rerun()
    else:
        st.info("Aucune présence enregistrée pour cette séance.")

non_pointes = lignes_par_statut["Non pointé"]
if non_pointes:
    with st.container(border=True):
        st.subheader("Marquer un étudiant absent")
        matricules_non_pointes = [ligne["Matricule"] for ligne in non_pointes]
        selection_absence = st.selectbox(
            "Étudiant non pointé",
            options=matricules_non_pointes,
        )
        if st.button("Marquer Absent", type="primary"):
            try:
                client.table("presence").insert(
                    {
                        "matricule": selection_absence,
                        "seance_id": seance["id"],
                        "date_pointage": instant.date().isoformat(),
                        "heure": instant.replace(tzinfo=None).time()
                        .replace(second=0, microsecond=0)
                        .isoformat(),
                        "statut": "Absent",
                    }
                ).execute()
            except APIError as exc:
                if exc.code == "23505":
                    st.error(
                        "Une présence existe déjà pour cet étudiant et cette séance."
                    )
                else:
                    st.error(f"Erreur Supabase (code {exc.code or 'inconnu'}).")
            except httpx.HTTPError as exc:
                st.error(f"Connexion impossible à Supabase : {type(exc).__name__}.")
            else:
                st.session_state["message_tableau"] = (
                    "L'étudiant a été marqué Absent."
                )
                st.rerun()

for statut, titre in (
    ("Présent", "Présents"),
    ("Retard", "Retardataires"),
    ("Absent", "Absents"),
    ("Non pointé", "Non pointés"),
):
    lignes = lignes_par_statut[statut]
    with st.expander(f"{titre} · {len(lignes)}", expanded=bool(lignes)):
        if statut == "Présent":
            st.success(titre)
        elif statut == "Absent":
            st.error(titre)
        else:
            st.warning(titre)
        if lignes:
            tableau = pd.DataFrame(lignes).style.map(
                lambda valeur: STYLES_STATUTS.get(str(valeur), ""),
                subset=["Statut"],
            )
            st.dataframe(tableau, width="stretch", hide_index=True)
        else:
            st.info("Aucun étudiant dans cette liste.")

