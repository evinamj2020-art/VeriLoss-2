import streamlit as st

from pathlib import Path


RACINE = Path(__file__).resolve().parent.parent

DOSSIER_LEGAL = RACINE / "legal"

LOGO = RACINE / "assets" / "logo.png"


DOCUMENTS = {
    "conditions": {
        "titre": "Conditions d'utilisation",
        "fichier": "conditions.md"
    },
    "confidentialite": {
        "titre": "Politique de confidentialité",
        "fichier": "confidentialite.md"
    },
    "methodologie": {
        "titre": "Méthodologie scientifique",
        "fichier": "methodologie.md"
    }
}


def afficher_document_legal(page):

    if page not in DOCUMENTS:
        st.error("Document introuvable.")
        return

    document = DOCUMENTS[page]

    fichier = DOSSIER_LEGAL / document["fichier"]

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
            "Retour",
            key="retour_document",
            use_container_width=True
        ):
            destination = st.session_state.pop(
                "retour_legal",
                "home"
            )

            st.session_state["page"] = destination
            st.rerun()

    st.divider()

    _, centre, _ = st.columns([1, 8, 1])

    with centre:

        if fichier.exists():

            contenu = fichier.read_text(
                encoding="utf-8"
            )

            if contenu.strip():
                st.markdown(contenu)

            else:
                st.title(document["titre"])
                st.info(
                    "Ce document est en cours "
                    "de rédaction."
                )

        else:
            st.error(
                "Le document demandé est indisponible."
            )

    st.divider()

    st.html("""
        <div class="veriloss-footer">
            © 2026 VeriLoss — Tous droits réservés.
        </div>
    """)