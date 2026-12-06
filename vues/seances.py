from datetime import time

import httpx
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client
from pointage import maintenant
from seance import indexer_classes_par_seance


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
    associations = (
        client.table("seance_classe")
        .select("seance_id,classe")
        .execute()
        .data
    )
except (APIError, httpx.HTTPError, RuntimeError, ValueError) as exc:
    if isinstance(exc, APIError) and exc.code in {
        "42P01",
        "PGRST204",
        "PGRST205",
    }:
        st.error(
            "La prise en charge des séances multi-classes n'est pas configurée. "
            "Exécutez schema_seance_classes.sql dans Supabase."
        )
    else:
        st.error(
            "Impossible de charger les séances depuis Supabase. "
            f"Erreur : {type(exc).__name__}."
        )
    st.stop()

classes_par_seance = indexer_classes_par_seance(associations)

with st.container(border=True):
    st.subheader("Créer une séance")
    if not classes:
        st.info("Ajoutez d'abord un étudiant pour pouvoir choisir sa classe.")
    else:
        date_heure_actuelle = maintenant()
        with st.form("formulaire_creation_seance"):
            intitule = st.text_input("Intitulé")
            classes_selectionnees = st.multiselect(
                "Classes",
                options=classes,
                placeholder="Choisissez une ou plusieurs classes",
            )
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
            elif not classes_selectionnees:
                st.error("Sélectionnez au moins une classe.")
            else:
                try:
                    client.rpc(
                        "creer_seance_avec_classes",
                        {
                            "p_intitule": intitule,
                            "p_classes": classes_selectionnees,
                            "p_date_seance": date_seance.isoformat(),
                            "p_heure_debut": heure_debut.isoformat(),
                        },
                    ).execute()
                except APIError as exc:
                    if exc.code == "23505":
                        st.error(
                            "Une séance existe déjà pour au moins une des classes "
                            "sélectionnées, à cette date et cette heure."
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
            options=["Toutes"] + sorted(
                {
                    classe
                    for seance in seances
                    for classe in classes_par_seance.get(
                        seance["id"], {seance["classe"]}
                    )
                }
            ),
        )
        seances_visibles = [
            seance
            for seance in seances
            if filtre_classe == "Toutes"
            or filtre_classe
            in classes_par_seance.get(seance["id"], {seance["classe"]})
        ]
        tableau_seances = [
            {
                "Intitulé": seance["intitule"],
                "Classes": ", ".join(
                    sorted(
                        classes_par_seance.get(seance["id"], {seance["classe"]})
                    )
                ),
                "Date": seance["date_seance"],
                "Heure de début": str(seance["heure_debut"])[:5],
            }
            for seance in seances_visibles
        ]
        st.dataframe(tableau_seances, width="stretch", hide_index=True)
    else:
        st.info("Aucune séance n'est enregistrée.")
