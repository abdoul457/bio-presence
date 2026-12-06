from pathlib import Path

import streamlit as st

from style import appliquer_style

LOGO = Path(__file__).parent / "assets" / "logo-tech-guys.png"

st.set_page_config(
    page_title="BIO-PRESENCE",
    page_icon=str(LOGO),
    layout="wide",
)
st.logo(str(LOGO), size="large")
appliquer_style()

if st.session_state.get("responsable"):
    pages = [
        st.Page("vues/tableau_de_bord.py", title="Tableau de bord", default=True),
        st.Page("vues/etudiants.py", title="Étudiants"),
        st.Page("vues/empreintes.py", title="Empreintes"),
        st.Page("vues/seances.py", title="Séances"),
        st.Page("vues/historique.py", title="Historique"),
        st.Page("vues/pointage.py", title="Pointage"),
        st.Page("vues/connexion.py", title="Connexion responsable"),
    ]
else:
    pages = [
        st.Page("vues/pointage.py", title="Pointage", default=True),
        st.Page("vues/connexion.py", title="Connexion responsable"),
    ]

navigation = st.navigation(pages, position="top")
if st.session_state.pop("ouvrir_tableau_de_bord", False):
    st.switch_page("vues/tableau_de_bord.py")
navigation.run()
