
import streamlit as st
import pandas as pd

from pathlib import Path
from html import escape

from views.navigation import naviguer


RACINE = Path(__file__).resolve().parent.parent

FICHIER_PRIX = (
    RACINE
    / "data"
    / "processed"
    / "matrice_prix_ajustes.csv"
)


@st.cache_data(show_spinner=False)
def obtenir_statistiques_donnees(
    chemin,
    modification
):

    prix = pd.read_csv(
        chemin,
        index_col=0,
        parse_dates=True
    )

    return {
        "nombre_actifs": len(prix.columns),
        "nombre_seances": len(prix),
        "date_debut": prix.index.min(),
        "date_fin": prix.index.max()
    }


def afficher_tableau_de_bord():

    utilisateur = st.session_state.get(
        "utilisateur"
    )

    if utilisateur is None:
        naviguer("login")

    prenom = escape(
        utilisateur["first_name"]
    )

    st.html(f"""
        <div class="dashboard-header">

            <div class="dashboard-eyebrow">
                ESPACE PERSONNEL / ACCUEIL
            </div>

            <h1>Bienvenue, {prenom}.</h1>

            <p>
                Comprendre le risque avant d'investir.
            </p>

        </div>
    """)

    st.html("""
        <div class="dashboard-hero">

            <div class="dashboard-eyebrow">
                GESTION DU RISQUE FINANCIER
            </div>

            <h2>
                Maîtrisez votre exposition au risque.
            </h2>

            <p>
                Composez votre portefeuille financier,
                explorez différents scénarios et
                estimez vos pertes potentielles
                à partir de modèles statistiques.
            </p>

        </div>
    """)

    col_action, _ = st.columns([1.3, 2])

    with col_action:

        if st.button(
            "Commencer une analyse",
            key="dashboard_new_analysis",
            type="primary",
            use_container_width=True
        ):

            naviguer("analysis")

    st.divider()

    st.subheader("Univers d'investissement")

    if FICHIER_PRIX.is_file():

        try:

            statistiques = obtenir_statistiques_donnees(
                str(FICHIER_PRIX),
                FICHIER_PRIX.stat().st_mtime_ns
            )

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Marché disponible",
                    "JSE"
                )

                st.caption("Afrique du Sud")

            with col2:

                st.metric(
                    "Actifs disponibles",
                    statistiques["nombre_actifs"]
                )

                st.caption("Actions cotées")

            with col3:

                st.metric(
                    "Séances historiques",
                    statistiques["nombre_seances"]
                )

                st.caption("Observations disponibles")

            st.caption(
                "Période historique : "
                f"{statistiques['date_debut']:%d/%m/%Y}"
                " — "
                f"{statistiques['date_fin']:%d/%m/%Y}"
            )

        except Exception:

            st.warning(
                "Impossible de charger les "
                "statistiques du marché."
            )

    else:

        st.warning(
            "Les données financières sont indisponibles."
        )

    st.divider()

    st.subheader("Analyses récentes")

    st.html("""
        <div class="dashboard-empty">

            <div class="empty-title">
                Historique des analyses
            </div>

            <div class="empty-description">
                Vos analyses enregistrées apparaîtront
                ici lorsque cette fonctionnalité
                sera disponible.
            </div>

        </div>
    """)

    st.divider()

    st.html("""
        <div class="veriloss-footer">
            © 2026 VeriLoss — Tous droits réservés.
        </div>
    """)
