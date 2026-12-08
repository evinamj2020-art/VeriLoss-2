
import streamlit as st

from pathlib import Path

from src.authentication import authentifier_utilisateur


RACINE = Path(__file__).resolve().parent.parent

LOGO = RACINE / "assets" / "logo.png"


def naviguer(page):

    st.session_state["page"] = page

    st.rerun()


def afficher_connexion():

    col_logo, col_marque, col_retour = st.columns(
        [1, 4, 2],
        vertical_alignment="center"
    )

    with col_logo:

        if LOGO.exists():
            st.image(str(LOGO), width=90)

    with col_marque:

        st.html("""
            <div class="brand-name">VeriLoss</div>
            <div class="brand-subtitle">
                INTELLIGENCE FINANCIÈRE
            </div>
        """)

    with col_retour:

        if st.button(
            "Retour à l'accueil",
            key="login_home",
            use_container_width=True
        ):
            naviguer("home")

    st.divider()

    _, centre, _ = st.columns([1, 2.2, 1])

    with centre:

        st.html("""
            <div class="auth-heading">
                <h1>Heureux de vous retrouver.</h1>
                <p>
                    Connectez-vous à votre espace
                    personnel VeriLoss.
                </p>
            </div>
        """)

        if st.session_state.pop(
            "inscription_reussie",
            False
        ):

            st.success(
                "Votre compte a été créé avec succès. "
                "Vous pouvez maintenant vous connecter."
            )

        with st.form(
            "formulaire_connexion",
            clear_on_submit=True,
            border=False
        ):

            email = st.text_input(
                "Adresse électronique",
                placeholder="Votre adresse électronique",
                max_chars=254
            )

            mot_de_passe = st.text_input(
                "Mot de passe",
                type="password",
                placeholder="Votre mot de passe",
                max_chars=128
            )

            soumettre = st.form_submit_button(
                "Se connecter",
                type="primary",
                use_container_width=True
            )

        if soumettre:

            if not email.strip() or not mot_de_passe:

                st.error(
                    "Veuillez renseigner tous les champs."
                )

            else:

                try:

                    with st.spinner(
                        "Vérification de vos identifiants..."
                    ):

                        utilisateur = authentifier_utilisateur(
                            email=email,
                            mot_de_passe=mot_de_passe
                        )

                    if utilisateur is None:

                        st.error(
                            "Adresse électronique ou "
                            "mot de passe incorrect."
                        )

                    else:

                        st.session_state[
                            "utilisateur"
                        ] = utilisateur

                        naviguer("dashboard")

                except Exception:

                    st.error(
                        "Une erreur technique est survenue. "
                        "Veuillez réessayer."
                    )

        st.divider()

        st.html("""
            <p style="text-align:center;">
                Vous n'avez pas encore de compte ?
            </p>
        """)

        if st.button(
            "Créer mon espace personnel",
            key="login_register",
            type="tertiary",
            use_container_width=True
        ):

            naviguer("register")

    st.divider()

    st.html("""
        <div class="veriloss-footer">
            © 2026 VeriLoss — Tous droits réservés.
        </div>
    """)
