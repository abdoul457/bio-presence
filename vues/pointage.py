import hashlib
from datetime import datetime, timezone

import cv2
import httpx
import numpy as np
import streamlit as st
from postgrest.exceptions import APIError

from db import obtenir_client
from pointage import enregistrer_pointage, maintenant


st.title("Pointage")
st.caption(
    "Identifiez-vous avec votre empreinte ou votre carte QR. "
    "La saisie du matricule reste disponible en secours."
)
st.page_link(
    "vues/connexion.py",
    label="Accéder à l'espace responsable",
    icon=":material/admin_panel_settings:",
)

resultat_affiche = st.session_state.get("resultat_pointage")
if resultat_affiche:
    with st.container(border=True):
        st.subheader("Résultat du passage")
        code = resultat_affiche["resultat"]
        message = resultat_affiche["message"]
        details = resultat_affiche["details"]

        if code == "accepte":
            libelle = message
            if details["statut"] == "Retard":
                st.warning(libelle)
            else:
                st.success(libelle)
            st.write(f"**Nom :** {details['nom']}")
            st.write(f"**Prénom :** {details['prenom']}")
            st.write(f"**Matricule :** {details['matricule']}")
            st.write(f"**Date :** {details['date']}")
            st.write(f"**Heure :** {details['heure'][:5]}")
            st.write(f"**Séance :** {details['seance']}")
        elif code == "deja_pointe":
            st.warning(message)
            st.write(f"**Premier pointage :** {details['date']} à {details['heure'][:5]}")
        else:
            st.error(message)
        st.caption(
            "Pour le pointage suivant, présentez un autre doigt ou une autre carte."
        )


@st.fragment(run_every=2)
def afficher_dernier_evenement() -> None:
    try:
        evenements = (
            obtenir_client()
            .table("evenement_pointage")
            .select("lu_le,source,matricule,resultat,message")
            .order("lu_le", desc=True)
            .limit(1)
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
        return
    except RuntimeError as exc:
        st.error(str(exc))
        return
    except httpx.HTTPError as exc:
        st.error(f"Connexion à Supabase impossible : {type(exc).__name__}.")
        return

    if not evenements:
        st.info("En attente d'un passage")
        return

    evenement = evenements[0]
    lu_le = datetime.fromisoformat(str(evenement["lu_le"]).replace("Z", "+00:00"))
    if lu_le.tzinfo is None:
        lu_le = lu_le.replace(tzinfo=timezone.utc)
    if (maintenant() - lu_le).total_seconds() > 30:
        st.info("En attente d'un passage")
        return

    resultat = evenement["resultat"]
    message = evenement["message"]
    if resultat == "accepte" and "Retard" in message:
        st.warning(message)
    elif resultat == "accepte":
        st.success(message)
    elif resultat == "deja_pointe":
        st.warning(message)
    else:
        st.error(message)
    st.caption(
        f"Source : {evenement['source']} · Matricule : "
        f"{evenement['matricule'] or 'inconnu'}"
    )


with st.container(border=True):
    st.subheader("1. Empreinte")
    st.caption("Le lecteur connecté transmet les passages à cette page.")
    afficher_dernier_evenement()

with st.container(border=True):
    st.subheader("2. Caméra (code QR)")
    st.caption(
        "La caméra du navigateur nécessite une adresse HTTPS ou localhost."
    )
    capture = st.camera_input("Présentez la carte QR", key="capture_qr")
    if capture:
        empreinte_image = hashlib.sha256(capture.getvalue()).hexdigest()
        if empreinte_image != st.session_state.get("derniere_capture_qr"):
            st.session_state["derniere_capture_qr"] = empreinte_image
            image = cv2.imdecode(
                np.frombuffer(capture.getvalue(), dtype=np.uint8),
                cv2.IMREAD_COLOR,
            )
            if image is None:
                st.error("Impossible de lire l'image de la caméra.")
            else:
                matricule_qr, points, _ = cv2.QRCodeDetector().detectAndDecode(image)
                if points is None:
                    st.warning("Aucun code QR lisible.")
                else:
                    try:
                        retour = enregistrer_pointage(
                            source="qr",
                            matricule=matricule_qr or None,
                        )
                    except (RuntimeError, ValueError) as exc:
                        st.session_state["resultat_pointage"] = {
                            "resultat": "refuse",
                            "message": str(exc),
                            "details": {},
                        }
                    else:
                        resultat, message, details = retour
                        st.session_state["resultat_pointage"] = {
                            "resultat": resultat,
                            "message": message,
                            "details": details,
                        }
                    st.rerun()

with st.container(border=True):
    st.subheader("3. Saisie du matricule (secours)")
    with st.form("formulaire_pointage_manuel"):
        matricule_saisi = st.text_input(
            "Matricule",
            placeholder="Saisissez le matricule de l'étudiant",
        )
        envoyer = st.form_submit_button(
            "Valider le pointage",
            type="primary",
        )

    if envoyer:
        matricule = matricule_saisi.strip()
        if not matricule:
            st.error("Champ vide : saisissez un matricule.")
        else:
            try:
                resultat, message, details = enregistrer_pointage(
                    source="manuel",
                    matricule=matricule,
                )
            except (RuntimeError, ValueError) as exc:
                st.session_state["resultat_pointage"] = {
                    "resultat": "refuse",
                    "message": str(exc),
                    "details": {},
                }
            else:
                st.session_state["resultat_pointage"] = {
                    "resultat": resultat,
                    "message": message,
                    "details": details,
                }
            st.rerun()
