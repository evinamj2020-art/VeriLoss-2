
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path
from src.risk_model import (
    ajuster_portefeuille,
    simuler_portefeuille,
    calculer_risque
)


# ==================================================
# 1. CONFIGURATION GENERALE
# ==================================================

RACINE = Path(__file__).resolve().parent
LOGO = RACINE / "assets" / "logo.png"

st.set_page_config(
    page_title="VeriLoss | Analyse des risques",
    page_icon=str(LOGO) if LOGO.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

EMERAUDE_FONCE = "#103D30"
EMERAUDE = "#047857"
EMERAUDE_VIF = "#10B981"
SAUGE = "#94A89E"
SAUGE_CLAIR = "#E8EFEB"
BLANC = "#FFFFFF"
FRAMBOISE = "#BE3455"
AMBRE = "#D6A34B"
CHARBON = "#26332E"
ARDOISE = "#64748B"

PALETTE = [
    EMERAUDE,
    SAUGE,
    AMBRE,
    FRAMBOISE,
    EMERAUDE_VIF
]

ENTREPRISES = {
    "MTN.JO": "MTN Group",
    "FSR.JO": "FirstRand",
    "NPN.JO": "Naspers",
    "SHP.JO": "Shoprite",
    "SOL.JO": "Sasol"
}


# ==================================================
# 2. IDENTITE VISUELLE
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #F4F7F5;
    color: #26332E;
}

[data-testid="stSidebar"] {
    background-color: #E8EFEB;
    border-right: 1px solid #D6E1DA;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #103D30;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE6DF;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 10px rgba(16, 61, 48, 0.05);
}

[data-testid="stMetricValue"] {
    color: #103D30;
    font-weight: 700;
}

.stButton > button {
    background-color: #047857;
    color: white;
    border-radius: 9px;
    min-height: 45px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #103D30;
    color: white;
    border-color: #103D30;
}

.veriloss-header {
    background: linear-gradient(
        110deg,
        #103D30,
        #047857
    );
    padding: 25px 30px;
    border-radius: 16px;
    margin-bottom: 20px;
}

.veriloss-header h1 {
    color: #FFFFFF;
    margin: 0;
    font-size: 38px;
}

.veriloss-header p {
    color: #E8EFEB;
    margin-top: 8px;
    font-size: 17px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. CHARGEMENT DES DONNEES
# ==================================================

@st.cache_data
def charger_csv(fichier, modification):

    return pd.read_csv(
        fichier,
        index_col="Date",
        parse_dates=["Date"]
    ).sort_index()


try:

    fichier_rendements = (
        RACINE / "data" / "processed"
        / "matrice_rendements_log.csv"
    )

    fichier_prix = (
        RACINE / "data" / "processed"
        / "matrice_prix_ajustes.csv"
    )

    rendements = charger_csv(
        fichier_rendements,
        fichier_rendements.stat().st_mtime
    )

    prix = charger_csv(
        fichier_prix,
        fichier_prix.stat().st_mtime
    )

except Exception as erreur:

    st.error(
        f"Impossible de charger les données : {erreur}"
    )

    st.stop()


# ==================================================
# 4. FONCTIONS UTILITAIRES
# ==================================================

def formater_montant(montant):

    return (
        f"{montant:,.2f}"
        .replace(",", " ")
        .replace(".", ",")
        + " ZAR"
    )


def formater_pct(valeur):

    return f"{valeur:.2f}".replace(".", ",") + " %"


def configurer_graphique(fig):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor=BLANC,
        plot_bgcolor=BLANC,
        font=dict(
            family="Arial",
            color=CHARBON,
            size=13
        ),
        margin=dict(
            l=25,
            r=25,
            t=40,
            b=25
        ),
        legend_title_text=""
    )

    return fig


# ==================================================
# 5. EN-TETE
# ==================================================

col_logo, col_titre = st.columns([1, 5])

with col_logo:

    if LOGO.exists():

        st.image(str(LOGO), width=160)

    else:

        st.warning("Logo introuvable.")

with col_titre:

    st.markdown("""
    <div class="veriloss-header">
        <h1>VeriLoss</h1>
        <p>
            Comprendre le risque avant d'investir.
        </p>
        <p>
            Plateforme d'analyse des risques
            financiers sur les marchés africains.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# 6. PANNEAU DE CONFIGURATION
# ==================================================

with st.sidebar:

    st.header("Configuration")

    st.selectbox(
        "Marché financier",
        ["Afrique du Sud — JSE"]
    )

    st.caption("Devise du marché : ZAR")

    symboles_disponibles = [
        symbole
        for symbole in ENTREPRISES
        if symbole in rendements.columns
        and symbole in prix.columns
    ]

    actions = st.multiselect(
        "Actions du portefeuille",
        options=symboles_disponibles,
        format_func=lambda s: ENTREPRISES[s]
    )

    capital = st.number_input(
        "Capital investi (ZAR)",
        min_value=1.0,
        value=1000000.0,
        step=1000.0
    )

    st.divider()

    st.subheader("Répartition du capital")

    ponderations = {}
    poids_valides = False

    # Réinitialisation des poids si la sélection change.

    selection = tuple(actions)

    if st.session_state.get("selection_precedente") != selection:

        if actions:

            quotient, reste = divmod(
                10000,
                len(actions)
            )

            for i, symbole in enumerate(actions):

                poids_initial = (
                    quotient + int(i < reste)
                ) / 100

                st.session_state[
                    f"poids_{symbole}"
                ] = poids_initial

        st.session_state[
            "selection_precedente"
        ] = selection

    if actions:

        for symbole in actions:

            poids = st.number_input(
                ENTREPRISES[symbole] + " (%)",
                min_value=0.0,
                max_value=100.0,
                step=0.01,
                format="%.2f",
                key=f"poids_{symbole}"
            )

            ponderations[symbole] = poids / 100

        total = sum(ponderations.values()) * 100

        st.progress(
            min(max(total / 100, 0.0), 1.0)
        )

        st.write(
            f"Total : {total:.2f} %"
        )

        poids_valides = np.isclose(
            total,
            100,
            atol=1e-6,
            rtol=0
        )

        if poids_valides:

            st.success("Répartition valide.")

        else:

            st.warning(
                "Le total doit être égal à 100 %."
            )

    else:

        st.info(
            "Sélectionnez au moins une action."
        )

    st.divider()

    st.subheader("Paramètres du risque")

    horizon = st.selectbox(
        "Horizon (séances boursières)",
        [1, 5, 10, 20, 30],
        index=2
    )

    confiance = st.selectbox(
        "Niveau de confiance",
        [0.95, 0.975, 0.99],
        index=2,
        format_func=lambda x: f"{x * 100:g} %"
    )

    n_simulations = st.selectbox(
        "Nombre de simulations",
        [10000, 25000, 50000, 100000],
        index=0
    )

    bouton = st.button(
        "Estimer le risque",
        type="primary",
        use_container_width=True,
        disabled=not poids_valides
    )

    st.divider()

    st.caption(
        "VeriLoss — Prototype 0.2"
    )


# ==================================================
# 7. ESTIMATION DU RISQUE
# ==================================================

configuration = (
    tuple(actions),
    tuple(ponderations.items()),
    capital,
    horizon,
    confiance,
    n_simulations,
    fichier_rendements.stat().st_mtime
)

if bouton:

    st.session_state.pop("analyse", None)

    try:

        with st.spinner(
            "Modélisation et simulation du portefeuille..."
        ):

            modeles = ajuster_portefeuille(
                rendements[actions]
            )

            simulations = simuler_portefeuille(
                modeles=modeles,
                ponderations=ponderations,
                horizon=horizon,
                n_simulations=n_simulations,
                seed=42
            )

            risque = calculer_risque(
                simulations=simulations,
                confiance=confiance,
                capital=capital
            )

            st.session_state["analyse"] = {
                "configuration": configuration,
                "risque": risque,
                "simulations": simulations
            }

    except Exception as erreur:

        st.error(
            f"Erreur pendant l'estimation : {erreur}"
        )


# ==================================================
# 8. TABLEAU DE BORD
# ==================================================

st.header("Tableau de bord financier")

st.caption(
    "Marché : Johannesburg Stock Exchange (JSE)"
    " | Devise : ZAR"
    " | Données au "
    + rendements.index.max().strftime("%d/%m/%Y")
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Capital investi",
    formater_montant(capital)
)

col2.metric(
    "Actions sélectionnées",
    len(actions)
)

col3.metric(
    "Horizon",
    f"{horizon} séances"
)

col4.metric(
    "Niveau de confiance",
    f"{confiance * 100:g} %"
)

st.divider()


# ==================================================
# 9. COMPOSITION DU PORTEFEUILLE
# ==================================================

if actions:

    st.subheader("Composition du portefeuille")

    if poids_valides:

        repartition = pd.DataFrame({
            "Entreprise": [
                ENTREPRISES[s] for s in actions
            ],
            "Poids": [
                ponderations[s] * 100
                for s in actions
            ],
            "Capital": [
                ponderations[s] * capital
                for s in actions
            ]
        })

        gauche, droite = st.columns([1, 1])

        with gauche:

            fig = px.pie(
                repartition,
                names="Entreprise",
                values="Poids",
                hole=0.65,
                color_discrete_sequence=PALETTE
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            fig.add_annotation(
                text="100 %",
                x=0.5,
                y=0.5,
                showarrow=False,
                font=dict(
                    size=24,
                    color=EMERAUDE_FONCE
                )
            )

            fig = configurer_graphique(fig)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with droite:

            tableau = repartition.copy()

            tableau["Poids"] = (
                tableau["Poids"].map(formater_pct)
            )

            tableau["Capital"] = (
                tableau["Capital"].map(formater_montant)
            )

            st.dataframe(
                tableau,
                hide_index=True,
                use_container_width=True
            )

    else:

        st.info(
            "Corrigez les pondérations pour afficher "
            "la répartition du capital."
        )


# ==================================================
# 10. EVOLUTION HISTORIQUE DES ACTIONS
# ==================================================

if actions:

    st.subheader("Performances historiques")

    periode = st.selectbox(
        "Période d'observation",
        [
            "1 an",
            "3 ans",
            "5 ans",
            "Historique complet"
        ],
        index=0
    )

    historique = prix[actions].copy()

    durees = {
        "1 an": 1,
        "3 ans": 3,
        "5 ans": 5
    }

    if periode in durees:

        debut = (
            historique.index.max()
            - pd.DateOffset(years=durees[periode])
        )

        historique = historique.loc[debut:]

    if not historique.empty:

        normalise = (
            historique / historique.iloc[0]
        ) * 100

        normalise = normalise.rename(
            columns=ENTREPRISES
        )

        fig = px.line(
            normalise,
            color_discrete_sequence=PALETTE
        )

        fig.update_layout(
            xaxis_title="Date",
            yaxis_title="Indice de performance (base 100)",
            hovermode="x unified"
        )

        fig.add_hline(
            y=100,
            line_dash="dot",
            line_color=ARDOISE
        )

        fig = configurer_graphique(fig)

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "Les cours ajustés sont normalisés à 100 "
            "au début de la période sélectionnée."
        )


# ==================================================
# 11. RESULTATS DU RISQUE
# ==================================================

analyse = st.session_state.get("analyse")

if (
    analyse is not None
    and analyse["configuration"] == configuration
):

    risque = analyse["risque"]
    simulations = analyse["simulations"]

    st.divider()

    st.header("Résultats de l'estimation")

    gauche, droite = st.columns(2)

    with gauche:

        st.metric(
            "Value at Risk — VaR",
            formater_pct(risque["VaR_pct"])
        )

        st.markdown(
            f"**{formater_montant(risque['VaR_montant'])}**"
        )

        st.caption(
            "Seuil de perte au niveau de confiance choisi."
        )

    with droite:

        st.metric(
            "Expected Shortfall — ES",
            formater_pct(risque["ES_pct"])
        )

        st.markdown(
            f"**{formater_montant(risque['ES_montant'])}**"
        )

        st.caption(
            "Perte moyenne dans les scénarios extrêmes."
        )


    # ==============================================
    # 12. DISTRIBUTION DES PERTES
    # ==============================================

    st.subheader("Distribution des pertes simulées")

    pertes = -np.expm1(simulations) * 100

    fig = go.Figure()

    fig.add_trace(
        go.Histogram(
            x=pertes,
            nbinsx=80,
            marker_color=EMERAUDE,
            opacity=0.85,
            name="Scénarios simulés"
        )
    )

    fig.add_vline(
        x=risque["VaR_pct"],
        line_color=AMBRE,
        line_width=3,
        line_dash="dash",
        annotation_text="VaR",
        annotation_position="top left"
    )

    fig.add_vline(
        x=risque["ES_pct"],
        line_color=FRAMBOISE,
        line_width=3,
        line_dash="dash",
        annotation_text="ES",
        annotation_position="top right"
    )

    fig.update_layout(
        xaxis_title="Perte du portefeuille (%)",
        yaxis_title="Nombre de scénarios",
        bargap=0.04
    )

    fig = configurer_graphique(fig)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.caption(
        "Les valeurs négatives représentent des gains. "
        "Les valeurs positives représentent des pertes."
    )


    # ==============================================
    # 13. INTERPRETATION
    # ==============================================

    st.subheader("Interprétation financière")

    probabilite = (1 - confiance) * 100

    st.markdown(
        f"""
        **Value at Risk (VaR)**

        Selon le modèle, sur un horizon de
        **{horizon} séance(s) boursière(s)**,
        la probabilité de dépasser le seuil de perte
        de **{formater_montant(risque["VaR_montant"])}**
        est approximativement de
        **{probabilite:g} %**.

        **Expected Shortfall (ES)**

        Dans les **{probabilite:g} %** de scénarios
        les plus défavorables, la perte moyenne
        est estimée à
        **{formater_montant(risque["ES_montant"])}**.
        """
    )

    st.warning(
        "Ces estimations ne garantissent pas "
        "l'absence de pertes supérieures. "
        "Le modèle reste en cours de validation."
    )

    st.caption(
        f"Estimation réalisée à partir de "
        f"{n_simulations:,} scénarios simulés."
    )

elif analyse is not None:

    st.info(
        "La configuration a changé. "
        "Relancez l'estimation du risque."
    )

else:

    st.info(
        "Configurez votre portefeuille dans le panneau "
        "latéral, puis cliquez sur « Estimer le risque »."
    )


# ==================================================
# 14. METHODOLOGIE ET LIMITES
# ==================================================

st.divider()

with st.expander("Méthodologie scientifique"):

    st.markdown("""
    VeriLoss repose sur :

    - Les cours historiques ajustés des actions.
    - Les rendements logarithmiques.
    - Le modèle GARCH(1,1) à innovations de Student.
    - La simulation historique filtrée (FHS).
    - Le rééchantillonnage conjoint des résidus.
    - La Value at Risk (VaR).
    - L'Expected Shortfall (ES).

    Les simulations représentent un portefeuille
    sans vente à découvert et sans rééquilibrage
    pendant l'horizon considéré.
    """)

with st.expander("Sources des données et limites"):

    st.markdown("""
    **Source :** Yahoo Finance, via yfinance.

    **Marché disponible :** Afrique du Sud (JSE).

    **Limites actuelles :**

    - Risque de change non intégré.
    - Frais de transaction non intégrés.
    - Risque de liquidité non modélisé explicitement.
    - Données historiques potentiellement imparfaites.
    - Backtesting scientifique restant à réaliser.
    - Dépendances historiques susceptibles d'évoluer.

    Les résultats sont des estimations statistiques,
    et non des garanties financières.
    """)

st.divider()

st.caption(
    "VeriLoss | Analyse quantitative des risques financiers "
    "| GARCH-t & FHS | Version 0.2"
)
