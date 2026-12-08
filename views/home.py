
import streamlit as st
from pathlib import Path
import base64


# ==========================================
# CHEMINS
# ==========================================

RACINE = Path(__file__).resolve().parent.parent
LOGO = RACINE / "assets" / "logo.png"


# ==========================================
# NAVIGATION
# ==========================================

def naviguer(page):

    st.session_state["page"] = page
    st.rerun()


# ==========================================
# PAGE D'ACCUEIL
# ==========================================

def afficher_accueil():

    # --------------------------------------
    # BARRE DE NAVIGATION
    # --------------------------------------

    logo, marque, espace, connexion = st.columns(
        [1.2, 3, 2.5, 1.5],
        vertical_alignment="center"
    )

    with logo:
        if LOGO.exists():
            logo_base64 = base64.b64encode(
                LOGO.read_bytes()
            ).decode("utf-8")

            st.html(f"""
                <img
                    src="data:image/png;base64,{logo_base64}"
                    alt="Logo VeriLoss"
                    style="
                        width: 110px;
                        max-width: 100%;
                        height: auto;
                        display: block;
                    "
                >
            """)
        else:
            st.error("Logo introuvable.")

    with marque:

        st.html("""
        <div class="brand-name">VeriLoss</div>
        <div class="brand-subtitle">
            INTELLIGENCE FINANCIÈRE
        </div>
        """)

    with connexion:

        if st.button(
            "Se connecter",
            key="nav_login",
            type="secondary",
            use_container_width=True
        ):

            naviguer("login")

    st.divider()

    # --------------------------------------
    # MESSAGE PRINCIPAL
    # --------------------------------------

    st.html("""
    <section class="hero">

        <div class="hero-label">
            L'intelligence financière au service
            de vos décisions
        </div>

        <div class="hero-title">
            Bienvenue sur VeriLoss.
        </div>

        <div class="hero-slogan">
            Comprendre le risque avant d'investir.
        </div>

        <div class="hero-description">
            Évaluez votre exposition aux risques
            financiers, anticipez les pertes
            potentielles et prenez des décisions
            mieux informées sur les marchés
            financiers africains.
        </div>

    </section>
    """)

    # --------------------------------------
    # CREATION DE COMPTE
    # --------------------------------------

    _, centre, _ = st.columns([1, 1.4, 1])

    with centre:

        if st.button(
            "Créer mon espace personnel",
            key="hero_register",
            type="primary",
            use_container_width=True
        ):

            naviguer("register")

        if st.button(
            "Vous avez déjà un compte ? Connectez-vous",
            key="hero_login",
            type="tertiary",
            use_container_width=True
        ):

            naviguer("login")

    st.divider()

    # --------------------------------------
    # LES TROIS PILIERS
    # --------------------------------------

    st.html("""
    <section class="pillars">

        <div class="pillar">

            <div class="pillar-title">
                Comprendre
            </div>

            <div class="pillar-description">
                Votre exposition au risque.
            </div>

        </div>

        <div class="pillar">

            <div class="pillar-title">
                Anticiper
            </div>

            <div class="pillar-description">
                Les pertes potentielles.
            </div>

        </div>

        <div class="pillar">

            <div class="pillar-title">
                Décider
            </div>

            <div class="pillar-description">
                Avec discernement.
            </div>

        </div>

    </section>
    """)

    st.divider()

    # --------------------------------------
    # LIENS INSTITUTIONNELS
    # --------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    liens = [
        (col1, "À propos", "about"),
        (col2, "Confidentialité", "confidentialite"),
        (col3, "Conditions d'utilisation", "conditions"),
        (col4, "Méthodologie", "methodologie")
    ]

    for colonne, titre, destination in liens:

        with colonne:

            if st.button(
                titre,
                key=f"footer_{destination}",
                type="tertiary",
                use_container_width=True
            ):

                naviguer(destination)

    # --------------------------------------
    # PIED DE PAGE
    # --------------------------------------

    st.html("""
    <div class="veriloss-footer">
        © 2026 VeriLoss — Tous droits réservés.
    </div>
    """)
