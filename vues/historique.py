import pandas as pd
import httpx
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client
from pointage import maintenant
from style import STYLES_STATUTS


st.title("Historique des présences")
st.caption("Filtrez et consultez les passages enregistrés par séance.")

try:
    client = obtenir_client()
    presences = (
        client.table("presence")
        .select("matricule,seance_id,date_pointage,heure,statut")
        .execute()
        .data
    )
    etudiants = (
        client.table("etudiant")
        .select("matricule,nom,prenom,classe")
        .execute()
        .data
    )
    seances = (
        client.table("seance")
        .select("id,intitule,classe,date_seance,heure_debut")
        .execute()
        .data
    )
except (APIError, httpx.HTTPError, RuntimeError, ValueError) as exc:
    st.error(
        "Impossible de charger l'historique depuis Supabase. "
        f"Erreur : {type(exc).__name__}."
    )
    st.stop()

etudiants_par_matricule = {
    etudiant["matricule"]: etudiant for etudiant in etudiants
}
seances_par_id = {seance["id"]: seance for seance in seances}
lignes = []

for presence in presences:
    etudiant = etudiants_par_matricule[presence["matricule"]]
    seance = seances_par_id[presence["seance_id"]]
    lignes.append(
        {
            "Matricule": etudiant["matricule"],
            "Nom": etudiant["nom"],
            "Prénom": etudiant["prenom"],
            "Classe": etudiant["classe"],
            "Séance": seance["intitule"],
            "Date": presence["date_pointage"],
            "Heure": str(presence["heure"])[:5],
            "Statut": presence["statut"],
        }
    )

classes = sorted({ligne["Classe"] for ligne in lignes})
matricules = sorted({ligne["Matricule"] for ligne in lignes})
with st.container(border=True):
    st.subheader("Filtres")
    col_classe, col_etudiant, col_statut = st.columns(3)

    with col_classe:
        classe_choisie = st.selectbox("Classe", options=["Toutes"] + classes)
    with col_etudiant:
        matricule_choisi = st.selectbox(
            "Étudiant",
            options=["Tous"] + matricules,
        )
    with col_statut:
        statut_choisi = st.selectbox(
            "Statut",
            options=["Tous", "Présent", "Retard", "Absent"],
        )

    filtrer_date = st.checkbox("Filtrer par date")
    date_choisie = None
    if filtrer_date:
        date_choisie = st.date_input(
            "Date",
            value=maintenant().date(),
        ).isoformat()

    recherche = st.text_input("Rechercher par matricule, nom, classe, date ou statut")

terme = recherche.strip().casefold()
resultats = [
    ligne
    for ligne in lignes
    if (classe_choisie == "Toutes" or ligne["Classe"] == classe_choisie)
    and (
        matricule_choisi == "Tous"
        or ligne["Matricule"] == matricule_choisi
    )
    and (statut_choisi == "Tous" or ligne["Statut"] == statut_choisi)
    and (date_choisie is None or ligne["Date"] == date_choisie)
    and (
        not terme
        or any(terme in str(valeur).casefold() for valeur in ligne.values())
    )
]

with st.container(border=True):
    st.subheader("Résultats")
    st.caption("Présent : vert · Retard : orange · Absent : rouge.")
    tri = st.selectbox(
        "Trier par",
        options=["Date", "Heure", "Classe", "Nom"],
    )
    cles_tri = {
        "Date": ("Date", "Heure"),
        "Heure": ("Heure", "Date"),
        "Classe": ("Classe", "Date", "Heure"),
        "Nom": ("Nom", "Prénom", "Date", "Heure"),
    }
    resultats.sort(
        key=lambda ligne: tuple(ligne[cle] for cle in cles_tri[tri]),
        reverse=tri in ("Date", "Heure"),
    )

    if resultats:
        tableau = pd.DataFrame(resultats).style.map(
            lambda valeur: STYLES_STATUTS.get(str(valeur), ""),
            subset=["Statut"],
        )
        st.dataframe(tableau, width="stretch", hide_index=True)
    else:
        st.info("Aucune présence ne correspond aux filtres.")
