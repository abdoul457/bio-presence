import httpx
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client


st.title("Empreintes")
st.caption("Consultez les liens entre les étudiants et les modèles du lecteur.")

try:
    client = obtenir_client()
    empreintes = (
        client.table("empreinte")
        .select("id_modele,matricule")
        .order("id_modele")
        .execute()
        .data
    )
    etudiants = (
        client.table("etudiant")
        .select("matricule,nom,prenom,classe")
        .order("nom")
        .execute()
        .data
    )
except APIError as exc:
    if exc.code in {"42P01", "PGRST204", "PGRST205"}:
        st.error(
            "Les tables du pointage réel sont absentes. "
            "Exécutez schema_pointage.sql dans Supabase."
        )
    else:
        st.error(f"Erreur Supabase (code {exc.code or 'inconnu'}).")
    st.stop()
except (httpx.HTTPError, RuntimeError, ValueError) as exc:
    st.error(f"Impossible de charger les empreintes : {type(exc).__name__}.")
    st.stop()

etudiants_par_matricule = {
    etudiant["matricule"]: etudiant for etudiant in etudiants
}
lignes = [
    {
        "ID modèle": empreinte["id_modele"],
        "Matricule": empreinte["matricule"],
        "Nom": etudiants_par_matricule[empreinte["matricule"]]["nom"],
        "Prénom": etudiants_par_matricule[empreinte["matricule"]]["prenom"],
        "Classe": etudiants_par_matricule[empreinte["matricule"]]["classe"],
    }
    for empreinte in empreintes
]

with st.container(border=True):
    st.subheader("Empreintes enregistrées")
    if lignes:
        st.dataframe(lignes, width="stretch", hide_index=True)
    else:
        st.info("Aucune empreinte n'est liée à un étudiant.")

with st.container(border=True):
    st.subheader("Retirer un lien")
    st.caption(
        "Cette action retire uniquement le lien dans la base. "
        "La suppression du modèle dans le lecteur se fait avec le programme lecteur."
    )
    if not empreintes:
        st.info("Aucun lien à retirer.")
    else:
        id_modele = st.selectbox(
            "Modèle à délier",
            options=[empreinte["id_modele"] for empreinte in empreintes],
            format_func=lambda identifiant: next(
                f'{identifiant} — {etudiants_par_matricule[empreinte["matricule"]]["prenom"]} '
                f'{etudiants_par_matricule[empreinte["matricule"]]["nom"]}'
                for empreinte in empreintes
                if empreinte["id_modele"] == identifiant
            ),
        )
        confirmer = st.checkbox(
            "Je confirme le retrait du lien dans la base de données."
        )
        if st.button(
            "Retirer le lien",
            type="primary",
            disabled=not confirmer,
        ):
            try:
                client.table("empreinte").delete().eq(
                    "id_modele", id_modele
                ).execute()
            except APIError as exc:
                st.error(f"Impossible de retirer le lien : code {exc.code or 'inconnu'}.")
            except httpx.HTTPError as exc:
                st.error(f"Connexion à Supabase impossible : {type(exc).__name__}.")
            else:
                st.success("Le lien a été retiré de la base.")
