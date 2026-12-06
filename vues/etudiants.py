import io

import httpx
import qrcode
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client


st.title("Étudiants")
st.caption("Recherchez, ajoutez ou modifiez les fiches des étudiants.")

try:
    client = obtenir_client()
    etudiants = (
        client.table("etudiant")
        .select("matricule,nom,prenom,classe")
        .order("nom")
        .execute()
        .data
    )
except (APIError, httpx.HTTPError, RuntimeError, ValueError) as exc:
    st.error(
        "Impossible de charger les étudiants depuis Supabase. "
        f"Erreur : {type(exc).__name__}."
    )
    st.stop()

etudiants = sorted(etudiants, key=lambda ligne: (ligne["nom"], ligne["prenom"]))

with st.container(border=True):
    st.subheader("Liste des étudiants")
    recherche = st.text_input("Rechercher par matricule, nom, prénom ou classe")
    terme = recherche.strip().casefold()
    resultats = [
        etudiant
        for etudiant in etudiants
        if not terme
        or any(
            terme in str(etudiant[colonne]).casefold()
            for colonne in ("matricule", "nom", "prenom", "classe")
        )
    ]

    if resultats:
        st.dataframe(resultats, width="stretch", hide_index=True)
    else:
        st.info("Aucun étudiant ne correspond à la recherche.")

with st.container(border=True):
    st.subheader("Carte QR")
    st.caption("Le code QR contient uniquement le matricule de l'étudiant.")
    if etudiants:
        matricules_qr = [etudiant["matricule"] for etudiant in etudiants]
        matricule_qr = st.selectbox(
            "Étudiant pour la carte",
            options=matricules_qr,
            format_func=lambda matricule: next(
                f'{ligne["prenom"]} {ligne["nom"]} — {matricule}'
                for ligne in etudiants
                if ligne["matricule"] == matricule
            ),
        )
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=8,
            border=4,
        )
        qr.add_data(matricule_qr)
        qr.make(fit=True)
        image_qr = qr.make_image(fill_color="#0B2644", back_color="#FFFFFF")
        image_buffer = io.BytesIO()
        image_qr.save(image_buffer, format="PNG")
        image_png = image_buffer.getvalue()
        st.image(image_png, caption=f"Carte QR — {matricule_qr}", width=220)
        st.download_button(
            "Télécharger la carte QR (PNG)",
            data=image_png,
            file_name=f"carte_qr_{matricule_qr}.png",
            mime="image/png",
        )
    else:
        st.info("Ajoutez un étudiant pour créer sa carte QR.")

with st.container(border=True):
    st.subheader("Ajouter un étudiant")
    with st.form("formulaire_ajout_etudiant"):
        nouveau_matricule = st.text_input("Matricule")
        nouveau_nom = st.text_input("Nom")
        nouveau_prenom = st.text_input("Prénom")
        nouvelle_classe = st.text_input("Classe", placeholder="Ex. MEC-1")
        ajouter = st.form_submit_button("Ajouter", type="primary")

    if ajouter:
        matricule = nouveau_matricule.strip()
        nom = nouveau_nom.strip()
        prenom = nouveau_prenom.strip()
        classe = nouvelle_classe.strip()
        if not all((matricule, nom, prenom, classe)):
            st.error("Champ vide : tous les champs sont obligatoires.")
        else:
            try:
                client.table("etudiant").insert(
                    {
                        "matricule": matricule,
                        "nom": nom,
                        "prenom": prenom,
                        "classe": classe,
                    }
                ).execute()
            except APIError as exc:
                if exc.code == "23505":
                    st.error("Matricule déjà utilisé. Choisissez-en un autre.")
                else:
                    st.error(f"Erreur Supabase (code {exc.code or 'inconnu'}).")
            except httpx.HTTPError as exc:
                st.error(f"Connexion impossible à Supabase : {type(exc).__name__}.")
            else:
                st.success(f"L'étudiant {prenom} {nom} a été ajouté.")

with st.container(border=True):
    st.subheader("Modifier une fiche")
    if not etudiants:
        st.info("Aucun étudiant à modifier.")
    else:
        matricules = [etudiant["matricule"] for etudiant in etudiants]
        selection = st.selectbox(
            "Étudiant à modifier",
            options=matricules,
            format_func=lambda matricule: next(
                f'{ligne["matricule"]} — {ligne["prenom"]} {ligne["nom"]}'
                for ligne in etudiants
                if ligne["matricule"] == matricule
            ),
        )
        fiche = next(
            etudiant for etudiant in etudiants if etudiant["matricule"] == selection
        )

        with st.form(f"formulaire_modification_{selection}"):
            st.text_input("Matricule", value=fiche["matricule"], disabled=True)
            nom_modifie = st.text_input(
                "Nom", value=fiche["nom"], key=f"nom_{selection}"
            )
            prenom_modifie = st.text_input(
                "Prénom", value=fiche["prenom"], key=f"prenom_{selection}"
            )
            classe_modifiee = st.text_input(
                "Classe", value=fiche["classe"], key=f"classe_{selection}"
            )
            modifier = st.form_submit_button(
                "Enregistrer les modifications",
                type="primary",
            )

        if modifier:
            nom_modifie = nom_modifie.strip()
            prenom_modifie = prenom_modifie.strip()
            classe_modifiee = classe_modifiee.strip()
            if not all((nom_modifie, prenom_modifie, classe_modifiee)):
                st.error("Champ vide : tous les champs sont obligatoires.")
            else:
                try:
                    client.table("etudiant").update(
                        {
                            "nom": nom_modifie,
                            "prenom": prenom_modifie,
                            "classe": classe_modifiee,
                        }
                    ).eq("matricule", selection).execute()
                except (APIError, httpx.HTTPError) as exc:
                    st.error(
                        "Impossible de modifier la fiche. "
                        f"Erreur : {type(exc).__name__}."
                    )
                else:
                    st.success("La fiche étudiant a été mise à jour.")
