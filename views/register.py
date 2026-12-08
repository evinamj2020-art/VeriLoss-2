
import streamlit as st

from pathlib import Path

from src.authentication import creer_utilisateur


RACINE = Path(__file__).resolve().parent.parent

LOGO = RACINE / "assets" / "logo.png"

DOSSIER_LEGAL = RACINE / "legal"

VERSION_CONDITIONS = "1.0"
VERSION_CONFIDENTIALITE = "1.0"


def naviguer(page):
    st.session_state["page"] = page
    st.rerun()


def documents_disponibles():

    fichiers = [
        DOSSIER_LEGAL / "conditions.md",
        DOSSIER_LEGAL / "confidentialite.md"
    ]

    return all(
        fichier.is_file()
        and fichier.read_text(
            encoding="utf-8"
        ).strip()
        for fichier in fichiers
    )


def afficher_inscription():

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
            key="register_home",
            use_container_width=True
        ):
            naviguer("home")

    st.divider()

    _, centre, _ = st.columns([1, 2.5, 1])

    with centre:

        st.html("""
            <div class="auth-heading">
                <h1>Créer votre compte</h1>
                <p>
                    Votre espace personnel
                    d'analyse des risques financiers.
                </p>
            </div>
        """)

        if not documents_disponibles():
            st.error(
                "Les documents juridiques sont "
                "indisponibles. L'inscription "
                "est temporairement désactivée."
            )
            return

        with st.expander(
            "Consulter les conditions d'utilisation"
        ):
            st.markdown(
                (DOSSIER_LEGAL / "conditions.md")
                .read_text(encoding="utf-8")
            )

        with st.expander(
            "Consulter la politique de confidentialité"
        ):
            st.markdown(
                (DOSSIER_LEGAL / "confidentialite.md")
                .read_text(encoding="utf-8")
            )

        with st.form(
            "formulaire_inscription",
            clear_on_submit=False,
            border=False
        ):

            col1, col2 = st.columns(2)

            with col1:
                prenom = st.text_input(
                    "Prénom",
                    placeholder="Votre prénom",
                    max_chars=100
                )

            with col2:
                nom = st.text_input(
                    "Nom",
                    placeholder="Votre nom",
                    max_chars=100
                )

            email = st.text_input(
                "Adresse électronique",
                placeholder="exemple@email.com",
                max_chars=254
            )

            mot_de_passe = st.text_input(
                "Mot de passe",
                type="password",
                max_chars=128,
                help="15 caractères minimum."
            )

            confirmation = st.text_input(
                "Confirmer le mot de passe",
                type="password",
                max_chars=128
            )

            st.caption(
                "Choisissez un mot de passe unique "
                "d'au moins 15 caractères."
            )

            st.divider()

            conditions = st.checkbox(
                "J'accepte les conditions d'utilisation."
            )

            confidentialite = st.checkbox(
                "J'ai pris connaissance de la "
                "politique de confidentialité."
            )

            soumettre = st.form_submit_button(
                "Créer mon compte",
                type="primary",
                use_container_width=True
            )

        if soumettre:

            if not all([
                prenom.strip(),
                nom.strip(),
                email.strip(),
                mot_de_passe,
                confirmation
            ]):
                st.error(
                    "Veuillez remplir tous les champs."
                )

            elif mot_de_passe != confirmation:
                st.error(
                    "Les mots de passe ne correspondent pas."
                )

            else:

                try:

                    with st.spinner(
                        "Création de votre compte..."
                    ):

                        creer_utilisateur(
                            prenom=prenom,
                            nom=nom,
                            email=email,
                            mot_de_passe=mot_de_passe,
                            conditions_acceptees=conditions,
                            confidentialite_lue=confidentialite,
                            version_conditions=VERSION_CONDITIONS,
                            version_confidentialite=VERSION_CONFIDENTIALITE
                        )

                    st.session_state[
                        "inscription_reussie"
                    ] = True

                    naviguer("login")

                except ValueError as erreur:
                    st.error(str(erreur))

                except Exception:
                    st.error(
                        "Une erreur technique est survenue. "
                        "Veuillez réessayer."
                    )

        st.divider()

        st.markdown(
            "<p style='text-align:center;'>"
            "Vous avez déjà un compte ?"
            "</p>",
            unsafe_allow_html=True
        )

        if st.button(
            "Connectez-vous",
            key="register_login",
            type="tertiary",
            use_container_width=True
        ):
            naviguer("login")

    st.divider()

    st.html("""
        <div class="veriloss-footer">
            © 2026 VeriLoss — Tous droits réservés.
        </div>
    """)
