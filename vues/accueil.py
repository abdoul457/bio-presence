from pathlib import Path
import time

import streamlit as st


ASSETS = Path(__file__).parent.parent / "assets"
IMAGES_ACCUEIL = (
    (
        ASSETS / "atelier-campus.jpg",
        "Atelier de formation avec des équipements et des postes de travail.",
        "Un aperçu d’un atelier et de ses équipements",
    ),
    (
        ASSETS / "groupe-projet.jpg",
        "Groupe réuni avec des ordinateurs lors d’une activité de projet.",
        "Une équipe réunie autour de projets technologiques.",
    ),
    (
        ASSETS / "atelier-technique.jpg",
        "Deux personnes observent ensemble le fonctionnement d’un équipement technique.",
        "Un accompagnement autour d’un équipement technique",
    ),
)
INDEX_IMAGE_KEY = "bp_accueil_index_image"
IMAGE_CHANGEE_KEY = "bp_accueil_image_changee_le"

if INDEX_IMAGE_KEY not in st.session_state:
    st.session_state[INDEX_IMAGE_KEY] = 0
if IMAGE_CHANGEE_KEY not in st.session_state:
    st.session_state[IMAGE_CHANGEE_KEY] = time.monotonic()


@st.fragment(run_every="5s")
def afficher_carrousel() -> None:
    maintenant = time.monotonic()
    if maintenant - st.session_state[IMAGE_CHANGEE_KEY] >= 5:
        st.session_state[INDEX_IMAGE_KEY] = (
            st.session_state[INDEX_IMAGE_KEY] + 1
        ) % len(IMAGES_ACCUEIL)
        st.session_state[IMAGE_CHANGEE_KEY] = maintenant

    index = st.session_state[INDEX_IMAGE_KEY]
    photo, description, legende = IMAGES_ACCUEIL[index]
    with st.container(key=f"bp_hero_image_{index}"):
        st.image(photo, alt=description, width="stretch")
        st.caption(f"{legende} · {index + 1}/{len(IMAGES_ACCUEIL)}")

st.space("small")

st.html(
    """
    <style>
    @keyframes bp-rise-in {
        from { opacity: 0; transform: translateY(18px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes bp-slide-in {
        from { opacity: 0; transform: translateX(22px); }
        to { opacity: 1; transform: translateX(0); }
    }
    .st-key-bp_hero_copy { animation: bp-rise-in 650ms ease-out both; }
    .st-key-bp_hero_image_0,
    .st-key-bp_hero_image_1,
    .st-key-bp_hero_image_2 { animation: bp-slide-in 800ms 120ms ease-out both; }
    .st-key-bp_feature_fingerprint { animation: bp-rise-in 600ms 80ms ease-out both; }
    .st-key-bp_feature_sessions { animation: bp-rise-in 600ms 180ms ease-out both; }
    .st-key-bp_feature_history { animation: bp-rise-in 600ms 280ms ease-out both; }
    @media (prefers-reduced-motion: reduce) {
        .st-key-bp_hero_copy,
        .st-key-bp_hero_image_0,
        .st-key-bp_hero_image_1,
        .st-key-bp_hero_image_2,
        .st-key-bp_feature_fingerprint,
        .st-key-bp_feature_sessions,
        .st-key-bp_feature_history {
            animation: none !important;
        }
    }
    </style>
    """
)

hero_copy, hero_photo = st.columns(
    [1.15, 0.85],
    gap="medium",
    vertical_alignment="center",
)

with hero_copy:
    with st.container(key="bp_hero_copy", gap="small"):
        st.badge(
            "Le suivi des présences, simplement",
            icon=":material/school:",
            color="blue",
        )
        st.title("Le pointage des étudiants, en toute simplicité.")
        st.markdown(
            "BIO-PRESENCE rassemble le pointage et le suivi des séances "
            "dans une application pensée pour le quotidien de votre établissement."
        )
        st.caption(
            "Carte QR · Empreinte digitale · Matricule en secours",
            text_alignment="left",
        )

        with st.container(
            horizontal=True,
            gap="small",
            vertical_alignment="center",
        ):
            st.page_link(
                "vues/pointage.py",
                label="**Accéder au pointage**",
                icon=":material/fingerprint:",
                width="content",
            )
            st.page_link(
                "vues/connexion.py",
                label="Espace responsable",
                icon=":material/admin_panel_settings:",
                width="content",
            )

with hero_photo:
    afficher_carrousel()

st.header("Un parcours clair, de l’identification au suivi", icon=":material/auto_awesome:")
st.caption(
    "Les outils essentiels pour organiser les séances et suivre les passages."
)

feature_columns = st.columns(3, gap="small")
features = [
    (
        feature_columns[0],
        "bp_feature_fingerprint",
        "Plusieurs façons de pointer",
        ":material/fingerprint:",
        "Les étudiants peuvent utiliser une empreinte via le lecteur R307, "
        "une carte QR ou la saisie de leur matricule en solution de secours.",
    ),
    (
        feature_columns[1],
        "bp_feature_sessions",
        "Des séances flexibles",
        ":material/calendar_month:",
        "Créez des séances et associez-les à une ou plusieurs classes pour "
        "adapter le pointage à votre organisation.",
    ),
    (
        feature_columns[2],
        "bp_feature_history",
        "Un suivi centralisé",
        ":material/query_stats:",
        "Consultez le tableau de bord et l’historique pour retrouver les "
        "présences et les retards enregistrés.",
    ),
]

for column, key, title, icon, description in features:
    with column:
        with st.container(border=True, key=key, gap="small"):
            st.subheader(title, icon=icon)
            st.write(description)

with st.container(border=True, gap="small"):
    st.subheader("Pensée aussi pour la confidentialité", icon=":material/verified_user:")
    st.write(
        "Les modèles d’empreintes restent sur le lecteur R307 : l’application "
        "ne conserve que leur identifiant. Le QR sert à identifier la carte, "
        "sans enregistrer l’image de la caméra."
    )
