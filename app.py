
import streamlit as st

from pathlib import Path

from views.home import afficher_accueil
from views.register import afficher_inscription
from views.login import afficher_connexion
from views.dashboard import afficher_tableau_de_bord
from views.legal import afficher_document_legal
from views.analysis import afficher_analyse
from views.navigation import afficher_navigation

from src.database import initialiser_base


RACINE = Path(__file__).resolve().parent

LOGO = RACINE / "assets" / "logo.png"


st.set_page_config(
    page_title="VeriLoss | Financial Risk Intelligence",
    page_icon=str(LOGO) if LOGO.exists() else "📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# Initialisation de la base de données

initialiser_base()


# Chargement du style graphique

fichier_css = RACINE / "assets" / "style.css"

if fichier_css.exists():

    css = fichier_css.read_text(
        encoding="utf-8"
    )

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


# Initialisation de la session

if "page" not in st.session_state:

    st.session_state["page"] = "home"

if "utilisateur" not in st.session_state:

    st.session_state["utilisateur"] = None


# Protection des pages privées

PAGES_PRIVEES = {
    "dashboard",
    "analysis",
    "history"
}

if (
    st.session_state["page"] in PAGES_PRIVEES
    and st.session_state["utilisateur"] is None
):

    st.session_state["page"] = "login"


# Redirection des utilisateurs connectés

if (
    st.session_state["utilisateur"] is not None
    and st.session_state["page"] in {
        "home",
        "login",
        "register"
    }
):

    st.session_state["page"] = "dashboard"


def retour_accueil():

    if st.button("Retour à l'accueil"):

        st.session_state["page"] = "home"

        st.rerun()


# Routeur principal

page = st.session_state["page"]

if page in {"dashboard", "analysis"}:
    afficher_navigation()


if page == "home":

    afficher_accueil()


elif page == "register":

    afficher_inscription()


elif page == "login":

    afficher_connexion()


elif page == "dashboard":

    afficher_tableau_de_bord()


elif page == "analysis":

    afficher_analyse()


elif page == "about":

    st.title("À propos de VeriLoss")

    st.write(
        "VeriLoss est une plateforme d'analyse "
        "quantitative des risques financiers, "
        "conçue pour les marchés africains."
    )

    retour_accueil()


elif page in [
    "conditions",
    "confidentialite",
    "methodologie"
]:

    afficher_document_legal(page)


else:

    st.session_state["page"] = "home"

    st.rerun()
