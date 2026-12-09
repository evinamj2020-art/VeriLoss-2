import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from pathlib import Path
from views.navigation import naviguer
from src.risk_model import estimer_risque_portefeuille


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
    """Charge la matrice historique des rendements logarithmiques."""
    rendements = pd.read_csv(
        chemin,
        index_col=0,
        parse_dates=True
    )

    rendements.index = pd.to_datetime(rendements.index)
    rendements = rendements.sort_index()

    return rendements


def formater_zar(valeur):
    """Formate un montant en rands sud-africains."""
    return f"{valeur:,.2f} ZAR".replace(",", " ")


def afficher_analyse():
    utilisateur = st.session_state.get("utilisateur")

    if utilisateur is None:
        naviguer("login")
        return

    st.title("Nouvelle analyse")
    st.write(
        "Composez votre portefeuille et estimez les pertes potentielles "
        "à partir des rendements historiques des actions sélectionnées."
    )
    st.divider()

    # Chargement de la matrice historique
    if not FICHIER_RENDEMENTS.is_file():
        st.error(
            "La matrice des rendements est introuvable : "
            "data/processed/matrice_rendements_log.csv"
        )
        return

    try:
        rendements_complets = charger_rendements(
            str(FICHIER_RENDEMENTS),
            FICHIER_RENDEMENTS.stat().st_mtime_ns
        )
    except Exception as erreur:
        st.error(f"Impossible de lire les données financières : {erreur}")
        return

    if rendements_complets.empty:
        st.error("La matrice des rendements ne contient aucune donnée.")
        return

    # 1. Marché
    st.subheader("01 — Marché financier")
    st.selectbox(
        "Marché disponible",
        ["Johannesburg Stock Exchange (JSE)"],
        disabled=True
    )
    st.caption("Afrique du Sud | Devise de référence : ZAR")
    st.divider()

    # 2. Choix des actions
    st.subheader("02 — Composition du portefeuille")

    actions_disponibles = [
        symbole
        for symbole in rendements_complets.columns
        if symbole in NOMS_ACTIONS
    ]

    actions = st.multiselect(
        "Sélectionnez les actions à inclure",
        options=actions_disponibles,
        format_func=lambda symbole: f"{NOMS_ACTIONS[symbole]} ({symbole})",
        placeholder="Choisir au moins deux actions"
    )

    if len(actions) < 2:
        st.info("Sélectionnez au moins deux actions pour configurer le portefeuille.")
        return

    st.divider()

    # 3. Pondérations
    st.subheader("03 — Répartition du capital")
    st.caption("La somme des pondérations doit être égale à 100 %.")

    nombre_actions = len(actions)
    base, reste = divmod(10000, nombre_actions)

    if st.session_state.get("configuration_actions") != tuple(actions):
        for i, symbole in enumerate(actions):
            poids_initial = (base + (1 if i < reste else 0)) / 100
            st.session_state[f"poids_{symbole}"] = poids_initial

        st.session_state["configuration_actions"] = tuple(actions)

    ponderations = {}

    for symbole in actions:
        poids = st.number_input(
            label=f"{NOMS_ACTIONS[symbole]} — pondération (%)",
            min_value=0.0,
            max_value=100.0,
            step=0.5,
            format="%.2f",
            key=f"poids_{symbole}"
        )
        ponderations[symbole] = poids / 100

    total_ponderations = sum(ponderations.values()) * 100

    col_total, col_status = st.columns([1, 2])
    with col_total:
        st.metric("Total réparti", f"{total_ponderations:.2f} %")

    poids_valides = (
        np.isclose(total_ponderations, 100.0, atol=1e-8, rtol=0)
        and all(poids > 0 for poids in ponderations.values())
    )

    with col_status:
        if poids_valides:
            st.success("Répartition valide.")
        else:
            st.warning(
                "Ajustez les pondérations : elles doivent toutes être positives "
                "et leur somme doit être exactement égale à 100 %."
            )

    st.divider()

    # 4. Paramètres de risque
    st.subheader("04 — Paramètres de l'analyse")

    col1, col2 = st.columns(2)

    with col1:
        capital = st.number_input(
            "Capital investi (ZAR)",
            min_value=1.0,
            value=100000.0,
            step=1000.0,
            format="%.2f"
        )

        horizon = st.selectbox(
            "Horizon de risque",
            options=[1, 5, 10, 20, 60],
            index=2,
            format_func=lambda valeur: f"{valeur} séance(s) de bourse"
        )

    with col2:
        confiance = st.selectbox(
            "Niveau de confiance",
            options=[0.95, 0.975, 0.99],
            index=2,
            format_func=lambda valeur: f"{valeur * 100:g} %"
        )

        nombre_simulations = st.selectbox(
            "Nombre de scénarios simulés",
            options=[10000, 25000, 50000, 100000],
            index=0,
            format_func=lambda valeur: f"{valeur:,}".replace(",", " ")
        )

    duree = st.selectbox("Historique utilisé", ["Tout l'historique", "5 ans", "3 ans", "2 ans"])
    st.caption(
        "Période historique disponible : "
        f"{rendements_complets.index.min():%d/%m/%Y} au "
        f"{rendements_complets.index.max():%d/%m/%Y}."
    )

    st.divider()

    # 5. Exécution effective du moteur de risque
    lancer = st.button(
        "Lancer l'analyse",
        type="primary",
        use_container_width=True,
        disabled=not poids_valides
    )

    if lancer:
        st.session_state.pop("dernier_resultat_veriloss", None)
        historique = rendements_complets.loc[:, actions].copy()
        if duree != "Tout l'historique":
            debut = historique.index.max() - pd.DateOffset(years=int(duree.split()[0]))
            historique = historique.loc[historique.index >= debut]
        historique = historique.replace([np.inf, -np.inf], np.nan).dropna()

        if len(historique) < 250:
            st.error(
                "Historique commun insuffisant : le modèle exige au moins "
                "250 observations valides pour chaque action sélectionnée."
            )
            return

        with st.spinner(
            "Estimation des modèles GARCH et simulation des scénarios "
            "de portefeuille. Cette opération peut prendre quelques instants..."
        ):
            try:
                resultat = estimer_risque_portefeuille(
                    rendements=historique,
                    ponderations=ponderations,
                    capital=float(capital),
                    horizon=int(horizon),
                    confiance=float(confiance),
                    n_simulations=int(nombre_simulations),
                    seed=42,
                    retourner_simulations=True
                )

            except Exception as erreur:
                st.error(
                    "Le calcul n'a pas pu aboutir. "
                    f"Le moteur a renvoyé le message suivant : {erreur}"
                )
                st.info(
                    "Vérifiez les données, les pondérations et la convergence "
                    "des modèles GARCH. Aucun résultat n'a été enregistré."
                )
                return

        st.session_state["dernier_resultat_veriloss"] = {
            "resultat": resultat,
            "actions": list(actions),
            "ponderations": dict(ponderations),
            "capital": float(capital),
            "horizon": int(horizon),
            "confiance": float(confiance),
            "observations": int(len(historique)),
            "duree": duree,
            "n_simulations": int(nombre_simulations),
            "date_debut": historique.index.min().strftime("%d/%m/%Y"),
            "date_fin": historique.index.max().strftime("%d/%m/%Y")
        }

    # 6. Affichage du dernier résultat calculé
    dernier = st.session_state.get("dernier_resultat_veriloss")

    if dernier is not None:
        if (dernier["actions"] != list(actions) or dernier["ponderations"] != ponderations
                or dernier["capital"] != capital or dernier["horizon"] != horizon
                or dernier["confiance"] != confiance or dernier["duree"] != duree
                or dernier["n_simulations"] != nombre_simulations):
            st.info("Les paramètres ont changé. Relancez l'analyse pour afficher les nouveaux résultats.")
            return
        resultat = dernier["resultat"]

        st.divider()
        st.subheader("05 — Résultats de l'analyse")

        st.caption(
            f"Portefeuille : {', '.join(dernier['actions'])} | "
            f"Capital : {formater_zar(dernier['capital'])} | "
            f"Horizon : {dernier['horizon']} séance(s) | "
            f"Confiance : {dernier['confiance'] * 100:g} %"
        )

        col_var, col_es = st.columns(2)

        with col_var:
            st.metric(
                f"VaR à {resultat['Confiance_pct']:g} %",
                formater_zar(resultat["VaR_montant"]),
                help=(
                    "Seuil de perte estimé au niveau de confiance choisi. "
                    "Selon le modèle, la perte devrait dépasser ce seuil "
                    "dans la fraction complémentaire des scénarios."
                )
            )
            st.caption(f"Variation seuil estimée : {resultat['VaR_pct']:.2f} %")

        with col_es:
            st.metric(
                "Expected Shortfall (ES)",
                formater_zar(resultat["ES_montant"]),
                help=(
                    "Perte moyenne estimée dans la queue défavorable, "
                    "au-delà du seuil de VaR."
                )
            )
            st.caption(f"Perte moyenne de queue : {resultat['ES_pct']:.2f} %")

        pertes = -np.expm1(resultat["Simulations"]) * dernier["capital"]
        seuil = resultat["VaR_montant"]
        es = resultat["ES_montant"]
        st.markdown("**Interprétation du risque**")
        st.write(f"Selon le modèle, le seuil de perte à {dernier['confiance'] * 100:g} % sur "
                 f"{dernier['horizon']} séance(s) est de {formater_zar(seuil)}. "
                 f"La perte moyenne des {100 * (1 - dernier['confiance']):g} % scénarios les plus défavorables "
                 f"est estimée à {formater_zar(es)}.")
        c1, c2 = st.columns(2)
        c1.metric("Pire perte simulée", formater_zar(float(pertes.max())))
        c2.metric("Fréquence des scénarios de perte", f"{100 * np.mean(pertes > 0):.2f} %")
        st.caption("Les pertes sont positives et les gains négatifs. La pire perte simulée n'est pas une borne garantie.")
        fig = go.Figure(go.Histogram(x=pertes, nbinsx=70, marker_color="#307C9E", name="Scénarios"))
        fig.add_vline(x=seuil, line_color="#D97706", line_dash="dash", annotation_text="VaR")
        fig.add_vline(x=es, line_color="#B91C1C", line_dash="dot", annotation_text="ES")
        fig.update_layout(title="Distribution des pertes simulées", xaxis_title="Perte (ZAR)", yaxis_title="Nombre de scénarios", bargap=0.04)
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Détails de la simulation")

        details = pd.DataFrame(
            [
                ("Actions sélectionnées", len(dernier["actions"])),
                ("Observations historiques communes", dernier["observations"]),
                ("Début de l'historique", dernier["date_debut"]),
                ("Fin de l'historique", dernier["date_fin"]),
                ("Horizon", f"{dernier['horizon']} séance(s)"),
                ("Nombre de scénarios", resultat["Nombre_simulations"]),
                ("Devise", "ZAR")
            ],
            columns=["Indicateur", "Valeur"]
        )

        st.dataframe(details, hide_index=True, use_container_width=True)

        st.subheader("Répartition du portefeuille")
        repartition = pd.DataFrame(
            [
                {
                    "Action": NOMS_ACTIONS[symbole],
                    "Symbole": symbole,
                    "Pondération": f"{poids * 100:.2f} %"
                }
                for symbole, poids in dernier["ponderations"].items()
            ]
        )
        st.dataframe(repartition, hide_index=True, use_container_width=True)

        rapport = {k: v for k, v in resultat.items() if k != "Simulations"}
        rapport.update({"Actions": "; ".join(dernier["actions"]),
                        "Ponderations_pct": "; ".join(f"{s}: {w*100:.2f}" for s,w in dernier["ponderations"].items()),
                        "Date_debut": dernier["date_debut"], "Date_fin": dernier["date_fin"],
                        "Observations": dernier["observations"], "Devise": "ZAR", "Seed": 42,
                        "Pire_perte_simulee_ZAR": float(pertes.max())})
        st.download_button("Télécharger les résultats (CSV)", pd.DataFrame([rapport]).to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"), "VeriLoss_resultats.csv", "text/csv")
        st.warning(
            "La VaR et l'Expected Shortfall sont des estimations statistiques "
            "conditionnelles aux données et au modèle. Elles ne représentent "
            "pas une perte maximale garantie et ne couvrent pas nécessairement "
            "les événements extrêmes absents de l'historique."
        )

    st.caption(
        "Méthode actuelle : modèles GARCH(1,1) à innovations Student et "
        "simulation Filtered Historical Simulation (FHS) multivariée. "
        "Les pondérations initiales sont conservées comme poids de départ ; "
        "le portefeuille n'est pas rééquilibré pendant l'horizon simulé."
    )
