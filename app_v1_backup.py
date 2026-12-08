import streamlit as st
import pandas as pd
import numpy as np

from pathlib import Path
from src.risk_model import estimer_risque_portefeuille


# CONFIGURATION DE LA PAGE

st.set_page_config(
    page_title="VeriLoss",
    page_icon="📊",
    layout="wide"
)

RACINE = Path(__file__).resolve().parent


# ENTREPRISES DISPONIBLES

ENTREPRISES = {
    "MTN.JO": "MTN Group",
    "FSR.JO": "FirstRand",
    "NPN.JO": "Naspers",
    "SHP.JO": "Shoprite",
    "SOL.JO": "Sasol"
}


# CHARGEMENT DES DONNEES

@st.cache_data
def charger_donnees():

    fichier = (
        RACINE
        / "data"
        / "processed"
        / "matrice_rendements_log.csv"
    )

    return pd.read_csv(
        fichier,
        index_col="Date",
        parse_dates=["Date"]
    ).sort_index()


# FORMATAGE DES MONTANTS

def formater_montant(montant):

    return (
        f"{montant:,.2f}"
        .replace(",", " ")
        .replace(".", ",")
        + " ZAR"
    )


# EN-TETE

st.title("VeriLoss")

st.subheader(
    "Comprendre le risque avant d'investir."
)

st.write(
    "Estimez le risque de perte de votre "
    "portefeuille d'actions."
)

st.divider()


# CHARGEMENT

try:

    rendements = charger_donnees()

except Exception as erreur:

    st.error(
        f"Impossible de charger les donnees : {erreur}"
    )

    st.stop()


# CONFIGURATION DU PORTEFEUILLE

st.header("1. Configuration du portefeuille")

st.selectbox(
    "Marche financier",
    ["Afrique du Sud - JSE"]
)

symboles_disponibles = [
    s for s in ENTREPRISES
    if s in rendements.columns
]

actions = st.multiselect(
    "Selectionnez vos actions",
    options=symboles_disponibles,
    format_func=lambda s: (
        f"{ENTREPRISES[s]} ({s})"
    )
)

capital = st.number_input(
    "Capital investi (ZAR)",
    min_value=1.0,
    value=1000000.0,
    step=1000.0
)


# PONDERATIONS

st.header("2. Repartition du capital")

ponderations = {}

if actions:

    for symbole in actions:

        poids = st.number_input(
            ENTREPRISES[symbole] + " (%)",
            min_value=0.0,
            max_value=100.0,
            value=round(100 / len(actions), 2),
            step=1.0,
            key=f"poids_{symbole}"
        )

        ponderations[symbole] = poids / 100

    total = sum(ponderations.values()) * 100

    st.write(f"Repartition totale : {total:.2f} %")

    poids_valides = np.isclose(
        total,
        100,
        atol=1e-6,
        rtol=0
    )

    if not poids_valides:

        st.warning(
            "La somme des ponderations "
            "doit etre egale a 100 %."
        )

else:

    poids_valides = False

    st.info("Selectionnez au moins une action.")


# PARAMETRES DU RISQUE

st.header("3. Parametres de l'estimation")

col1, col2 = st.columns(2)

with col1:

    horizon = st.selectbox(
        "Horizon (seances boursieres)",
        [1, 5, 10, 20, 30],
        index=2
    )

with col2:

    confiance = st.selectbox(
        "Niveau de confiance",
        [0.95, 0.975, 0.99],
        index=2,
        format_func=lambda x: f"{x * 100:g} %"
    )


# ESTIMATION DU RISQUE

bouton = st.button(
    "Estimer la perte",
    type="primary",
    disabled=not poids_valides
)

if bouton:

    try:

        with st.spinner(
            "Analyse du portefeuille en cours..."
        ):

            risque = estimer_risque_portefeuille(
                rendements=rendements[actions],
                ponderations=ponderations,
                capital=capital,
                horizon=horizon,
                confiance=confiance,
                n_simulations=10000,
                seed=42
            )

        st.divider()

        st.header("4. Resultats de l'estimation")

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Seuil de perte (VaR)",
                f"{risque['VaR_pct']:.2f} %"
            )

            st.write(
                formater_montant(
                    risque["VaR_montant"]
                )
            )

        with col2:

            st.metric(
                "Perte moyenne extreme (ES)",
                f"{risque['ES_pct']:.2f} %"
            )

            st.write(
                formater_montant(
                    risque["ES_montant"]
                )
            )

        st.subheader("Interpretation")

        probabilite = (1 - confiance) * 100

        st.write(
            f"Selon le modele, sur un horizon "
            f"de {horizon} seance(s), la probabilite "
            f"de depasser le seuil de perte de "
            f"{formater_montant(risque['VaR_montant'])} "
            f"est approximativement de "
            f"{probabilite:g} %."
        )

        st.write(
            f"Dans les {probabilite:g} % de scenarios "
            f"les plus defavorables, la perte moyenne "
            f"est estimee a "
            f"{formater_montant(risque['ES_montant'])}."
        )

        st.caption(
            "Date de reference des donnees : "
            + rendements.index.max().strftime(
                "%d/%m/%Y"
            )
        )

        st.warning(
            "Ces estimations ne constituent pas "
            "une garantie contre des pertes superieures. "
            "Le modele reste en cours de validation."
        )

    except Exception as erreur:

        st.error(
            f"Erreur pendant l'estimation : {erreur}"
        )


# PIED DE PAGE

st.divider()

st.caption(
    "VeriLoss | GARCH-t et simulation historique "
    "filtree | Version prototype 0.1"
)