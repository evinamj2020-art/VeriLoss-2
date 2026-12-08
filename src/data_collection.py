import numpy as np
import pandas as pd
import yfinance as yf
from pathlib import Path


def telecharger_donnees(symbole, debut, fin):
    """
    Télécharge les données historiques
    d'une action depuis Yahoo Finance.
    """

    donnees = yf.download(
        symbole,
        start=debut,
        end=fin,
        interval="1d",
        auto_adjust=False,
        progress=False
    )

    if donnees.empty:
        raise ValueError(
            f"Aucune donnée disponible pour {symbole}"
        )

    if isinstance(donnees.columns, pd.MultiIndex):
        donnees.columns = (
            donnees.columns.get_level_values(0)
        )

    donnees.columns.name = None
    donnees.index.name = "Date"

    return donnees.sort_index()


def controler_qualite(donnees):
    """
    Analyse automatiquement la qualité
    des données financières téléchargées.
    """

    tolerance = 0.01

    incoherences = donnees[
        (donnees["High"] + tolerance < donnees["Low"]) |
        (donnees["High"] + tolerance < donnees["Open"]) |
        (donnees["High"] + tolerance < donnees["Close"]) |
        (donnees["Low"] - tolerance > donnees["Open"]) |
        (donnees["Low"] - tolerance > donnees["Close"])
    ]

    rapport = {
        "Nombre_observations": len(donnees),
        "Premiere_date": donnees.index.min(),
        "Derniere_date": donnees.index.max(),
        "Valeurs_manquantes": int(donnees.isna().sum().sum()),
        "Dates_dupliquees": int(donnees.index.duplicated().sum()),
        "Volumes_nuls": int((donnees["Volume"] == 0).sum()),
        "Volumes_negatifs": int((donnees["Volume"] < 0).sum()),
        "Prix_ajustes_invalides": int(
            (donnees["Adj Close"] <= 0).sum()
        ),
        "Prix_ajustes_non_finis": int(
            (~np.isfinite(donnees["Adj Close"])).sum()
        ),
        "Incoherences_OHLC": len(incoherences)
    }

    return rapport, incoherences


def preparer_donnees(donnees):
    """
    Prépare les données financières destinées
    à la modélisation du risque.
    """

    # Vérification des colonnes nécessaires
    colonnes = ["Adj Close", "Volume"]

    if not all(c in donnees.columns for c in colonnes):
        raise ValueError("Colonnes nécessaires manquantes.")

    # Sélection des variables utiles
    propres = donnees[colonnes].copy()

    # Vérification des dates dupliquées
    if propres.index.duplicated().any():
        raise ValueError("Dates dupliquées détectées.")

    # Vérification des valeurs manquantes
    if propres.isna().any().any():
        raise ValueError("Valeurs manquantes détectées.")

    # Vérification des valeurs numériques
    if not np.isfinite(propres.to_numpy()).all():
        raise ValueError("Valeurs non finies détectées.")

    # Vérification des prix ajustés
    if (propres["Adj Close"] <= 0).any():
        raise ValueError("Prix ajustés invalides.")

    # Vérification des volumes
    if (propres["Volume"] < 0).any():
        raise ValueError("Volumes négatifs détectés.")

    # Exclusion provisoire des volumes nuls
    propres = propres[propres["Volume"] > 0]

    # Classement chronologique
    propres = propres.sort_index()

    # Renommage de la colonne
    propres = propres.rename(
        columns={"Adj Close": "Adjusted_Close"}
    )

    if propres.empty:
        raise ValueError("Aucune observation exploitable.")

    return propres


def sauvegarder_donnees(
    symbole,
    donnees_brutes,
    donnees_propres,
    rapport,
    incoherences,
    racine
):
    """
    Sauvegarde les données financières et
    les rapports de qualité au format CSV.
    """

    racine = Path(racine)

    # Définition des dossiers
    dossier_raw = racine / "data" / "raw"
    dossier_processed = racine / "data" / "processed"
    dossier_quality = racine / "data" / "quality"

    # Création automatique des dossiers
    for dossier in [
        dossier_raw,
        dossier_processed,
        dossier_quality
    ]:
        dossier.mkdir(parents=True, exist_ok=True)

    # Normalisation du symbole boursier
    nom = symbole.replace(".", "_")

    # Définition des fichiers
    fichiers = {
        "raw": dossier_raw / f"{nom}_raw.csv",
        "processed": dossier_processed / f"{nom}_processed.csv",
        "incoherences": dossier_quality / f"{nom}_incoherences.csv",
        "volumes_nuls": dossier_quality / f"{nom}_volumes_nuls.csv",
        "rapport": dossier_quality / f"{nom}_rapport.csv"
    }

    # Sauvegarde des données brutes
    donnees_brutes.to_csv(fichiers["raw"])

    # Sauvegarde des données préparées
    donnees_propres.to_csv(fichiers["processed"])

    # Sauvegarde des incohérences
    incoherences.to_csv(fichiers["incoherences"])

    # Sauvegarde des volumes nuls
    donnees_brutes[
        donnees_brutes["Volume"] == 0
    ].to_csv(fichiers["volumes_nuls"])

    # Sauvegarde du rapport de qualité
    pd.DataFrame([rapport]).to_csv(
        fichiers["rapport"],
        index=False
    )

    return fichiers


def collecter_action(symbole, debut, fin, racine):
    """
    Automatise la collecte, le contrôle,
    la préparation et la sauvegarde
    des données financières d'une action.
    """

    # Étape 1 : téléchargement
    donnees_brutes = telecharger_donnees(
        symbole, debut, fin
    )

    # Étape 2 : contrôle de qualité
    rapport, incoherences = controler_qualite(
        donnees_brutes
    )

    # Étape 3 : préparation
    donnees_propres = preparer_donnees(
        donnees_brutes
    )

    # Informations complémentaires
    rapport["Symbole"] = symbole

    rapport["Observations_conservees"] = len(
        donnees_propres
    )

    rapport["Observations_exclues"] = (
        len(donnees_brutes) - len(donnees_propres)
    )

    rapport["Taux_conservation_pct"] = round(
        100 * len(donnees_propres) / len(donnees_brutes),
        2
    )

    # Étape 4 : sauvegarde
    fichiers = sauvegarder_donnees(
        symbole,
        donnees_brutes,
        donnees_propres,
        rapport,
        incoherences,
        racine
    )

    # Regroupement des résultats
    return {
        "symbole": symbole,
        "donnees_brutes": donnees_brutes,
        "donnees_propres": donnees_propres,
        "rapport": rapport,
        "incoherences": incoherences,
        "fichiers": fichiers
    }


def collecter_plusieurs_actions(
    symboles, debut, fin, racine
):
    """
    Automatise la collecte de plusieurs actions
    et génère un rapport global de qualité.
    """

    resultats = {}
    rapports = []
    erreurs = []

    for symbole in dict.fromkeys(symboles):

        print(f"Collecte en cours : {symbole}")

        try:

            resultat = collecter_action(
                symbole,
                debut,
                fin,
                racine
            )

            resultats[symbole] = resultat

            rapports.append(resultat["rapport"])

            print(f"Collecte réussie : {symbole}")

        except Exception as erreur:

            erreurs.append({
                "Symbole": symbole,
                "Erreur": str(erreur)
            })

            print(f"Échec de la collecte : {symbole}")
            print(str(erreur))

    # Construction des rapports globaux
    rapport_global = pd.DataFrame(rapports)

    rapport_erreurs = pd.DataFrame(
        erreurs,
        columns=["Symbole", "Erreur"]
    )

    # Dossier de sauvegarde
    dossier_quality = Path(racine) / "data" / "quality"

    dossier_quality.mkdir(
        parents=True,
        exist_ok=True
    )

    # Sauvegarde des rapports
    rapport_global.to_csv(
        dossier_quality / "rapport_global.csv",
        index=False
    )

    rapport_erreurs.to_csv(
        dossier_quality / "rapport_erreurs.csv",
        index=False
    )

    return resultats, rapport_global, rapport_erreurs