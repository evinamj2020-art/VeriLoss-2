
import streamlit as st

from pathlib import Path


RACINE = Path(__file__).resolve().parent.parent

LOGO = RACINE / "assets" / "logo.png"


def naviguer(page):

    st.session_state["page"] = page

    st.rerun()


def deconnecter():

    st.session_state.clear()

    st.session_state["page"] = "home"

    st.rerun()


def afficher_navigation():

    utilisateur = st.session_state.get("utilisateur")

    if utilisateur is None:
        return

    page_actuelle = st.session_state.get(
        "page", "dashboard"
    )

    with st.sidebar:

        if LOGO.exists():
            st.image(str(LOGO), width=100)

        st.html("""
            <div class="sidebar-brand">
                VeriLoss
            </div>
            <div class="sidebar-subtitle">
                INTELLIGENCE FINANCIÈRE
            </div>
        """)

        st.divider()

        st.caption("ESPACE DE TRAVAIL")

        pages = [
            ("Tableau de bord", "dashboard"),
            ("Nouvelle analyse", "analysis"),
            ("Historique", "history"),
            ("Mes rapports", "reports")
        ]

        for titre, destination in pages:

            if st.button(
                titre,
                key=f"nav_{destination}",
                type=(
                    "primary"
                    if page_actuelle == destination
                    else "tertiary"
                ),
                use_container_width=True
            ):

                naviguer(destination)

        st.divider()

        st.caption("RESSOURCES")

        if st.button(
            "Méthodologie scientifique",
            key="nav_methodologie",
            type="tertiary",
            use_container_width=True
        ):

            st.session_state[
                "retour_legal"
            ] = page_actuelle

            naviguer("methodologie")

        st.divider()

        st.caption("ESPACE UTILISATEUR")

        st.text(
            f"{utilisateur['first_name']} "
            f"{utilisateur['last_name']}"
        )

        if st.button(
            "Mon compte",
            key="nav_account",
            type=(
                "primary"
                if page_actuelle == "account"
                else "tertiary"
            ),
            use_container_width=True
        ):

            naviguer("account")

        if st.button(
            "Se déconnecter",
            key="nav_logout",
            type="secondary",
            use_container_width=True
        ):

            deconnecter()
