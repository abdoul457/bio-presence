from datetime import time

import httpx
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client
from pointage import maintenant


st.title("Séances")
st.caption("Consultez les séances et créez celles qui serviront au pointage.")

try:
    client = obtenir_client()
    etudiants = client.table("etudiant").select("classe").execute().data
    classes = sorted({etudiant["classe"] for etudiant in etudiants})
    seances = (
        client.table("seance")
        .select("id,intitule,classe,date_seance,heure_debut")
        .order("date_seance", desc=True)
        .order("heure_debut")
        .execute()
        .data
    )
except (APIError, httpx.HTTPError, RuntimeError, ValueError) as exc:
    st.error(
        "Impossible de charger les séances depuis Supabase. "
        f"Erreur : {type(exc).__name__}."
    )
    st.stop()

with st.container(border=True):
    st.subheader("Créer une séance")
    if not classes:
        st.info("Ajoutez d'abord un étudiant pour pouvoir choisir sa classe.")
    else:
        date_heure_actuelle = maintenant()
        with st.form("formulaire_creation_seance"):
            intitule = st.text_input("Intitulé")
            classe = st.selectbox("Classe", options=classes)
            date_seance = st.date_input(
                "Date",
                value=date_heure_actuelle.date(),
            )
            heure_debut = st.time_input(
                "Heure de début",
                value=time(8, 0),
                step=60,
            )
            creer = st.form_submit_button("Créer la séance", type="primary")

        if creer:
            intitule = intitule.strip()
            if not intitule:
                st.error("Champ vide : saisissez l'intitulé de la séance.")
            else:
                try:
                    client.table("seance").insert(
                        {
                            "intitule": intitule,
                            "classe": classe,
                            "date_seance": date_seance.isoformat(),
                            "heure_debut": heure_debut.isoformat(),
                        }
                    ).execute()
                except APIError as exc:
                    if exc.code == "23505":
                        st.error(
                            "Une séance existe déjà pour cette classe, "
                            "cette date et cette heure."
                        )
                    else:
                        st.error(f"Erreur Supabase (code {exc.code or 'inconnu'}).")
                except httpx.HTTPError as exc:
                    st.error(
                        f"Connexion impossible à Supabase : {type(exc).__name__}."
                    )
                else:
                    st.success("La séance a été créée.")

with st.container(border=True):
    st.subheader("Séances enregistrées")
    if seances:
        filtre_classe = st.selectbox(
            "Filtrer par classe",
            options=["Toutes"] + sorted({seance["classe"] for seance in seances}),
        )
        seances_visibles = [
            seance
            for seance in seances
            if filtre_classe == "Toutes" or seance["classe"] == filtre_classe
        ]
        st.dataframe(seances_visibles, width="stretch", hide_index=True)
    else:
        st.info("Aucune séance n'est enregistrée.")
