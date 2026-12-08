import streamlit as st
import pandas as pd
import numpy as np

from pathlib import Path
from views.navigation import naviguer


RACINE = Path(__file__).resolve().parent.parent

FICHIER_RENDEMENTS = (
    RACINE
    / "data"
    / "processed"
    / "matrice_rendements_log.csv"
)


NOMS_ACTIONS = {
    "MTN.JO": "MTN Group",
    "FSR.JO": "FirstRand",
    "NPN.JO": "Naspers",
    "SHP.JO": "Shoprite",
    "SOL.JO": "Sasol"
}


@st.cache_data(show_spinner=False)
def charger_rendements(chemin, modification):

    rendements = pd.read_csv(
        chemin,
        index_col=0,
        parse_dates=True
    )

    return rendements


def afficher_analyse():

    if st.session_state.get("utilisateur") is None:

        naviguer("login")
        return

    st.title("Nouvelle analyse")

    st.write(
        "Configurez votre portefeuille et estimez "
        "votre exposition au risque financier."
    )

    st.divider()

    # Chargement des données financières

    if not FICHIER_RENDEMENTS.is_file():

        st.error(
            "Les données financières sont indisponibles."
        )

        return

    try:

        rendements = charger_rendements(
            str(FICHIER_RENDEMENTS),
            FICHIER_RENDEMENTS.stat().st_mtime_ns
        )

    except Exception:

        st.error(
            "Impossible de charger les données financières."
        )

        return

    # 1. Marché financier

    st.subheader("01 — Marché financier")

    st.selectbox(
        "Sélectionnez un marché",
        ["Johannesburg Stock Exchange (JSE)"]
    )

    st.caption(
        "Afrique du Sud | Devise : ZAR"
    )

    st.divider()

    # 2. Sélection des actions

    st.subheader("02 — Composition du portefeuille")

    actions_disponibles = [
        symbole
        for symbole in rendements.columns
        if symbole in NOMS_ACTIONS
    ]

    actions = st.multiselect(
        "Sélectionnez les actions de votre portefeuille",
        options=actions_disponibles,
        format_func=lambda symbole: (
            f"{NOMS_ACTIONS[symbole]} — {symbole}"
        ),
        placeholder="Choisir une ou plusieurs actions"
    )

    if not actions:

        st.info(
            "Sélectionnez au moins une action "
            "pour poursuivre."
        )

        return

    st.divider()

    # 3. Pondérations

    st.subheader("03 — Pondérations du portefeuille")

    st.caption(
        "Répartissez 100 % du capital "
        "entre les actions sélectionnées."
    )

    nombre_actions = len(actions)

    base, reste = divmod(
        10000,
        nombre_actions
    )

    if st.session_state.get(
        "configuration_actions"
    ) != tuple(actions):

        for i, symbole in enumerate(actions):

            poids_initial = (
                base + (1 if i < reste else 0)
            ) / 100

            st.session_state[
                f"poids_{symbole}"
            ] = poids_initial

        st.session_state[
            "configuration_actions"
        ] = tuple(actions)

    ponderations = {}

    for symbole in actions:

        poids = st.number_input(
            label=f"{NOMS_ACTIONS[symbole]} (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.01,
            format="%.2f",
            key=f"poids_{symbole}"
        )

        ponderations[symbole] = poids / 100

    total = sum(ponderations.values()) * 100

    st.metric(
        "Total des pondérations",
        f"{total:.2f} %"
    )

    poids_valides = (
        np.isclose(
            total,
            100,
            atol=1e-8,
            rtol=0
        )
        and all(
            poids > 0
            for poids in ponderations.values()
        )
    )

    if poids_valides:

        st.success(
            "Les pondérations sont valides."
        )

    else:

        st.warning(
            "Chaque pondération doit être positive "
            "et leur somme doit être égale à 100 %."
        )

    st.divider()

    # 4. Paramètres de simulation

    st.subheader("04 — Paramètres de simulation")

    col1, col2 = st.columns(2)

    with col1:

        capital = st.number_input(
            "Capital investi (ZAR)",
            min_value=1.0,
            value=1000000.0,
            step=1000.0,
            format="%.2f"
        )

        horizon = st.selectbox(
            "Horizon de risque",
            options=[1, 5, 10, 20, 60],
            index=2,
            format_func=lambda x: (
                f"{x} séance(s) de bourse"
            )
        )

    with col2:

        confiance = st.selectbox(
            "Niveau de confiance",
            options=[0.95, 0.975, 0.99],
            index=2,
            format_func=lambda x: (
                f"{x * 100:g} %"
            )
        )

        nombre_simulations = st.selectbox(
            "Nombre de simulations",
            options=[
                10000,
                25000,
                50000,
                100000
            ],
            format_func=lambda x: (
                f"{x:,}".replace(",", " ")
            )
        )

    st.divider()

    # 5. Validation de la configuration

    if st.button(
        "Lancer l'analyse",
        type="primary",
        use_container_width=True,
        disabled=not poids_valides
    ):

        st.success(
            "Configuration du portefeuille validée."
        )

        st.info(
            "Le moteur de calcul sera connecté "
            "dans la prochaine étape."
        )

    st.caption(
        "Les estimations de risque sont statistiques "
        "et ne constituent pas une garantie "
        "contre les pertes financières."
    )