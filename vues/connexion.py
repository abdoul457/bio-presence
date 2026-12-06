import streamlit as st


st.title("Connexion responsable")
st.caption("Connectez-vous pour gérer les étudiants, les empreintes et les séances.")

if st.session_state.get("responsable"):
    with st.container(border=True):
        st.success("Vous êtes connecté en tant que responsable.")
        if st.button("Se déconnecter", type="secondary"):
            st.session_state["responsable"] = False
            st.rerun()
else:
    try:
        mot_de_passe_attendu = st.secrets["MOT_DE_PASSE_RESPONSABLE"]
    except (FileNotFoundError, KeyError):
        st.error(
            "Configurez MOT_DE_PASSE_RESPONSABLE dans "
            ".streamlit/secrets.toml."
        )
        st.stop()

    if not isinstance(mot_de_passe_attendu, str) or not mot_de_passe_attendu:
        st.error(
            "Configurez MOT_DE_PASSE_RESPONSABLE dans "
            ".streamlit/secrets.toml."
        )
        st.stop()

    with st.container(border=True):
        with st.form("formulaire_connexion"):
            mot_de_passe = st.text_input("Mot de passe", type="password")
            connexion = st.form_submit_button("Se connecter", type="primary")

    if connexion:
        if not mot_de_passe:
            st.error("Champ vide : saisissez le mot de passe.")
        elif mot_de_passe == mot_de_passe_attendu:
            st.session_state["responsable"] = True
            st.session_state["ouvrir_tableau_de_bord"] = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")
