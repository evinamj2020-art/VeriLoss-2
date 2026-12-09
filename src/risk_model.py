import numpy as np
import pandas as pd
from arch import arch_model


def ajuster_garch(rendements):
    """
    Ajuste un modele GARCH(1,1) avec innovations
    suivant une loi de Student standardisee.

    Parametre
    ---------
    rendements : pd.Series
        Rendements logarithmiques sous forme decimale.

    Retour
    ------
    resultat : ARCHModelResult
        Resultat de l'estimation du modele.
    """

    if not isinstance(rendements, pd.Series):
        raise TypeError(
            "Les rendements doivent etre une Series pandas."
        )

    if len(rendements) < 250:
        raise ValueError(
            "Nombre de rendements insuffisant."
        )

    if not np.isfinite(rendements.to_numpy()).all():
        raise ValueError(
            "Les rendements contiennent des valeurs invalides."
        )

    if rendements.std() <= 0:
        raise ValueError(
            "La variance des rendements doit etre positive."
        )

    rendements_pct = rendements * 100

    modele = arch_model(
        rendements_pct,
        mean="Constant",
        vol="GARCH",
        p=1,
        q=1,
        dist="t",
        rescale=False
    )

    resultat = modele.fit(disp="off")

    if resultat.convergence_flag != 0:
        raise RuntimeError(
            "Le modele GARCH n'a pas converge."
        )

    return resultat


def extraire_residus(resultat):
    """
    Extrait les residus standardises du modele GARCH.
    """

    residus = resultat.std_resid.dropna()

    if not np.isfinite(residus.to_numpy()).all():
        raise ValueError("Residus invalides.")

    if residus.std(ddof=0) <= 0:
        raise ValueError("Variance des residus nulle.")

    residus = (
        residus - residus.mean()
    ) / residus.std(ddof=0)

    return residus


def simuler_fhs(
    resultat,
    horizon=1,
    n_simulations=10000,
    seed=42
):
    """
    Simule les rendements futurs par FHS.

    Retourne les rendements logarithmiques cumules
    sous forme decimale.
    """

    if horizon < 1 or n_simulations < 1:
        raise ValueError("Parametres de simulation invalides.")

    rng = np.random.default_rng(seed)

    parametres = resultat.params

    mu = parametres["mu"]
    omega = parametres["omega"]
    alpha = parametres["alpha[1]"]
    beta = parametres["beta[1]"]

    residus = extraire_residus(resultat).to_numpy()

    variance = np.full(
        n_simulations,
        resultat.conditional_volatility.iloc[-1] ** 2
    )

    choc = np.full(
        n_simulations,
        resultat.resid.iloc[-1]
    )

    rendements_cumules = np.zeros(n_simulations)

    for jour in range(horizon):

        variance = (
            omega
            + alpha * choc ** 2
            + beta * variance
        )

        innovations = rng.choice(
            residus,
            size=n_simulations,
            replace=True
        )

        choc = np.sqrt(variance) * innovations

        rendement = mu + choc

        rendements_cumules += rendement

    return rendements_cumules / 100


def calculer_risque(
    simulations,
    confiance=0.99,
    capital=1000000
):
    """
    Calcule la VaR et l'Expected Shortfall
    a partir des rendements logarithmiques simules.
    """

    simulations = np.asarray(
        simulations,
        dtype=float
    )

    if simulations.ndim != 1 or simulations.size == 0:
        raise ValueError("Simulations invalides.")

    if not np.isfinite(simulations).all():
        raise ValueError("Valeurs non finies.")

    if not 0 < confiance < 1:
        raise ValueError("Niveau de confiance invalide.")

    if not np.isfinite(capital) or capital <= 0:
        raise ValueError("Capital invalide.")

    # Conversion en rendements simples
    rendements_simples = np.expm1(simulations)

    # Transformation des rendements en pertes
    pertes = -rendements_simples

    if not np.isfinite(pertes).all():
        raise ValueError("Pertes non finies.")

    # Calcul de la VaR empirique
    var = np.quantile(
        pertes,
        confiance,
        method="inverted_cdf"
    )

    # Calcul de l'Expected Shortfall empirique
    pertes_triees = np.sort(pertes)[::-1]

    masse = len(pertes) * (1 - confiance)

    n = int(np.floor(masse))
    fraction = masse - n

    somme = pertes_triees[:n].sum()

    if fraction > 0:
        somme += fraction * pertes_triees[n]

    es = somme / masse

    return {
        "Confiance_pct": confiance * 100,
        "Capital": capital,
        "VaR_pct": var * 100,
        "VaR_montant": var * capital,
        "ES_pct": es * 100,
        "ES_montant": es * capital,
        "Nombre_simulations": len(pertes)
    }


def ajuster_portefeuille(rendements):
    """
    Ajuste un modele GARCH-t pour chaque action.
    """

    if not isinstance(rendements, pd.DataFrame):
        raise TypeError("Un DataFrame est attendu.")

    if rendements.empty:
        raise ValueError("Portefeuille vide.")

    if rendements.columns.has_duplicates:
        raise ValueError("Actions dupliquees.")

    if not rendements.index.is_unique:
        raise ValueError("Dates dupliquees.")

    if not rendements.index.is_monotonic_increasing:
        raise ValueError("Dates non ordonnees.")

    modeles = {}

    for symbole in rendements.columns:

        modeles[symbole] = ajuster_garch(
            rendements[symbole]
        )

    return modeles


def simuler_portefeuille(
    modeles,
    ponderations,
    horizon=10,
    n_simulations=10000,
    seed=42
):
    """
    Simule un portefeuille par FHS multivariee
    avec ponderations initiales fixes et sans
    reequilibrage pendant l'horizon.
    """

    symboles = list(modeles.keys())

    if not symboles:
        raise ValueError("Portefeuille vide.")

    if set(ponderations) != set(symboles):
        raise ValueError("Ponderations incompatibles.")

    poids = np.array(
        [ponderations[s] for s in symboles],
        dtype=float
    )

    if not np.isfinite(poids).all():
        raise ValueError("Ponderations invalides.")

    if (poids < 0).any():
        raise ValueError("Ponderations negatives.")

    if not np.isclose(poids.sum(), 1, atol=1e-8):
        raise ValueError(
            "La somme des ponderations doit etre 1."
        )

    if (
        not isinstance(horizon, (int, np.integer))
        or horizon < 1
        or not isinstance(n_simulations, (int, np.integer))
        or n_simulations < 1
    ):
        raise ValueError("Parametres invalides.")

    rng = np.random.default_rng(seed)

    # Matrice des residus historiques synchronises
    residus = pd.concat(
        {
            s: extraire_residus(modeles[s])
            for s in symboles
        },
        axis=1,
        join="inner"
    ).dropna()

    if len(residus) < 250:
        raise ValueError("Historique commun insuffisant.")

    if not np.isfinite(residus.to_numpy()).all():
        raise ValueError("Residus invalides.")

    innovations_historiques = residus.to_numpy()

    # Parametres GARCH de chaque action
    mu = np.array([
        modeles[s].params["mu"]
        for s in symboles
    ])

    omega = np.array([
        modeles[s].params["omega"]
        for s in symboles
    ])

    alpha = np.array([
        modeles[s].params["alpha[1]"]
        for s in symboles
    ])

    beta = np.array([
        modeles[s].params["beta[1]"]
        for s in symboles
    ])

    variance_initiale = np.array([
        modeles[s].conditional_volatility.iloc[-1] ** 2
        for s in symboles
    ])

    choc_initial = np.array([
        modeles[s].resid.iloc[-1]
        for s in symboles
    ])

    variance = np.tile(
        variance_initiale,
        (n_simulations, 1)
    )

    choc = np.tile(
        choc_initial,
        (n_simulations, 1)
    )

    rendements_cumules = np.zeros(
        (n_simulations, len(symboles))
    )

    for jour in range(horizon):

        variance = (
            omega
            + alpha * choc ** 2
            + beta * variance
        )

        # Meme date historique pour toutes les actions
        indices = rng.integers(
            0,
            len(innovations_historiques),
            size=n_simulations
        )

        innovations = innovations_historiques[indices]

        choc = np.sqrt(variance) * innovations

        rendements_cumules += mu + choc

    # Conversion des rendements en valeurs relatives
    valeurs_finales = np.exp(
        rendements_cumules / 100
    )

    valeurs_portefeuille = valeurs_finales @ poids

    if (
        not np.isfinite(valeurs_portefeuille).all()
        or (valeurs_portefeuille <= 0).any()
    ):
        raise ValueError("Scenarios financiers invalides.")

    # Rendements logarithmiques du portefeuille
    return np.log(valeurs_portefeuille)


def estimer_risque_portefeuille(
    rendements,
    ponderations,
    capital=1000000,
    horizon=10,
    confiance=0.99,
    n_simulations=10000,
    seed=42,
    retourner_simulations=False
):
    """
    Fonction principale du moteur VeriLoss.
    """

    modeles = ajuster_portefeuille(rendements)

    simulations = simuler_portefeuille(
        modeles=modeles,
        ponderations=ponderations,
        horizon=horizon,
        n_simulations=n_simulations,
        seed=seed
    )

    risque = calculer_risque(
        simulations=simulations,
        confiance=confiance,
        capital=capital
    )

    risque["Horizon"] = horizon
    risque["Nombre_actions"] = len(modeles)

    if retourner_simulations:
        risque["Simulations"] = simulations

    return risque