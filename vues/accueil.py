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
IMAGE_PAUSE_KEY = "bp_accueil_images_en_pause"
IMAGE_CHANGEE_KEY = "bp_accueil_image_changee_le"

if INDEX_IMAGE_KEY not in st.session_state:
    st.session_state[INDEX_IMAGE_KEY] = 0
if IMAGE_PAUSE_KEY not in st.session_state:
    st.session_state[IMAGE_PAUSE_KEY] = False
if IMAGE_CHANGEE_KEY not in st.session_state:
    st.session_state[IMAGE_CHANGEE_KEY] = time.monotonic()


def afficher_image_precedente() -> None:
    st.session_state[INDEX_IMAGE_KEY] = (
        st.session_state[INDEX_IMAGE_KEY] - 1
    ) % len(IMAGES_ACCUEIL)
    st.session_state[IMAGE_CHANGEE_KEY] = time.monotonic()


def afficher_image_suivante() -> None:
    st.session_state[INDEX_IMAGE_KEY] = (
        st.session_state[INDEX_IMAGE_KEY] + 1
    ) % len(IMAGES_ACCUEIL)
    st.session_state[IMAGE_CHANGEE_KEY] = time.monotonic()


def basculer_pause_images() -> None:
    st.session_state[IMAGE_PAUSE_KEY] = not st.session_state[IMAGE_PAUSE_KEY]
    st.session_state[IMAGE_CHANGEE_KEY] = time.monotonic()


@st.fragment(run_every="5s")
def afficher_carrousel() -> None:
    maintenant = time.monotonic()
    if (
        not st.session_state[IMAGE_PAUSE_KEY]
        and maintenant - st.session_state[IMAGE_CHANGEE_KEY] >= 5
    ):
        st.session_state[INDEX_IMAGE_KEY] = (
            st.session_state[INDEX_IMAGE_KEY] + 1
        ) % len(IMAGES_ACCUEIL)
        st.session_state[IMAGE_CHANGEE_KEY] = maintenant

    index = st.session_state[INDEX_IMAGE_KEY]
    photo, description, legende = IMAGES_ACCUEIL[index]
    with st.container(key=f"bp_hero_image_{index}"):
        st.image(photo, alt=description, width="stretch")
        st.caption(f"{legende} · {index + 1}/{len(IMAGES_ACCUEIL)}")

        precedent, pause, suivant = st.columns(3, gap="small")
        with precedent:
            st.button(
                "Précédent",
                icon=":material/arrow_back:",
                key="bp_accueil_image_precedente",
                on_click=afficher_image_precedente,
                width="stretch",
            )
        with pause:
            en_pause = st.session_state[IMAGE_PAUSE_KEY]
            st.button(
                "Reprendre" if en_pause else "Pause",
                icon=":material/play_arrow:" if en_pause else ":material/pause:",
                key="bp_accueil_pause_images",
                on_click=basculer_pause_images,
                width="stretch",
            )
        with suivant:
            st.button(
                "Suivant",
                icon=":material/arrow_forward:",
                key="bp_accueil_image_suivante",
                on_click=afficher_image_suivante,
                width="stretch",
            )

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

st.space("medium")
hero_copy, hero_photo = st.columns([1.05, 0.95], gap="large", vertical_alignment="center")

with hero_copy:
    with st.container(key="bp_hero_copy"):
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

        action, manager = st.columns(2, gap="small")
        with action:
            st.page_link(
                "vues/pointage.py",
                label="Accéder au pointage",
                icon=":material/fingerprint:",
                width="stretch",
            )
        with manager:
            st.page_link(
                "vues/connexion.py",
                label="Espace responsable",
                icon=":material/admin_panel_settings:",
                width="stretch",
            )

with hero_photo:
    afficher_carrousel()

st.space("large")
st.header("Un parcours clair, de l’identification au suivi", icon=":material/auto_awesome:")
st.caption(
    "Les outils essentiels pour organiser les séances et suivre les passages."
)

feature_columns = st.columns(3, gap="medium")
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
        with st.container(border=True, key=key):
            st.subheader(title, icon=icon)
            st.write(description)

with st.container(border=True):
    st.subheader("Pensée aussi pour la confidentialité", icon=":material/verified_user:")
    st.write(
        "Les modèles d’empreintes restent sur le lecteur R307 : l’application "
        "ne conserve que leur identifiant. Le QR sert à identifier la carte, "
        "sans enregistrer l’image de la caméra."
    )
