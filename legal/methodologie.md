
# Méthodologie scientifique de VeriLoss

Version : 1.0
Date : 7 décembre 2026

## 1. Objectif scientifique

VeriLoss est une plateforme d'estimation quantitative
du risque de marché des portefeuilles financiers.

Son objectif est d'évaluer la distribution des pertes
potentielles associées à un portefeuille, pour un
horizon temporel et un niveau de confiance donnés.

## 2. Sources des données

La première version exploite les données historiques
du marché boursier sud-africain, Johannesburg Stock
Exchange (JSE), accessibles par Yahoo Finance.

La période historique actuellement exploitée s'étend
de janvier 2016 à novembre 2026.

Les données utilisées sont principalement les cours
de clôture ajustés des actifs financiers.

## 3. Prétraitement des données

Les données financières font l'objet de contrôles
portant notamment sur :

- Les valeurs manquantes ;
- Les observations dupliquées ;
- Les prix non positifs ;
- Les volumes de transaction ;
- La cohérence des données OHLC ;
- La concordance des dates de cotation ;
- Les anomalies de rendement.

Les actifs présentant des anomalies importantes
non résolues peuvent être temporairement exclus.

## 4. Calcul des rendements

Les rendements logarithmiques sont calculés selon :

$$
r_t=\ln\left(\frac{P_t}{P_{t-1}}\right)
$$

où :

- $P_t$ représente le prix ajusté à la date t ;
- $P_{t-1}$ représente le prix ajusté précédent ;
- $r_t$ représente le rendement logarithmique.

## 5. Modélisation de la volatilité

VeriLoss utilise un modèle GARCH(1,1) avec
une distribution de Student standardisée.

L'équation des rendements est :

$$
r_t=\mu+\varepsilon_t
$$

avec :

$$
\varepsilon_t=\sigma_t z_t
$$

La variance conditionnelle est modélisée par :

$$
\sigma_t^2=
\omega+
\alpha\varepsilon_{t-1}^2+
\beta\sigma_{t-1}^2
$$

Les paramètres sont estimés à partir des données
historiques par maximum de vraisemblance.

La distribution de Student permet de mieux
représenter les queues épaisses fréquemment
observées dans les rendements financiers.

## 6. Simulation historique filtrée

La méthode Filtered Historical Simulation (FHS)
combine la modélisation de la volatilité avec
le rééchantillonnage des résidus standardisés.

Les principales étapes sont :

1. Estimation du modèle GARCH pour chaque actif ;
2. Extraction des résidus standardisés ;
3. Centrage et normalisation des résidus ;
4. Rééchantillonnage des innovations historiques ;
5. Simulation récursive de la volatilité ;
6. Construction des trajectoires de rendement ;
7. Calcul des pertes potentielles.

Les résidus des différents actifs sont
rééchantillonnés conjointement par date afin
de préserver leur dépendance contemporaine
historique.

La distribution de Student intervient dans
l'estimation du modèle GARCH. Les innovations
simulées par FHS proviennent des résidus
historiques et non directement de cette loi.

## 7. Modélisation du portefeuille

Soit un portefeuille composé de n actifs,
avec des pondérations initiales $w_i$ telles que :

$$
\sum_{i=1}^{n}w_i=1
$$

Les pondérations sont non négatives.

Pour chaque scénario simulé, la valeur finale
du portefeuille est calculée par :

$$
V_H=V_0\sum_{i=1}^{n}w_i e^{R_{i,H}}
$$

où :

- $V_0$ est le capital initial ;
- $V_H$ est la valeur finale du portefeuille ;
- $R_{i,H}$ est le rendement logarithmique
  cumulé de l'actif i sur l'horizon H.

Cette formulation correspond à une stratégie
de détention sans rééquilibrage intermédiaire.

## 8. Value at Risk (VaR)

La Value at Risk représente un quantile
de la distribution des pertes.

Pour un niveau de confiance c :

$$
\operatorname{VaR}_c(L)
=\inf\{l:F_L(l)\geq c\}
$$

Une VaR de 10 % au niveau de confiance de 99 %
signifie que, selon le modèle estimé, la
probabilité de dépasser une perte de 10 %
est au plus de 1 %.

La VaR ne représente pas une perte maximale
garantie.

## 9. Expected Shortfall (ES)

L'Expected Shortfall mesure la perte moyenne
dans la fraction des scénarios les plus
défavorables.

Sa définition générale est :

$$
\operatorname{ES}_c(L)=
\frac{1}{1-c}
\int_c^1\operatorname{VaR}_u(L)\,du
$$

Contrairement à la VaR, l'Expected Shortfall
renseigne sur la gravité moyenne des pertes
situées dans la queue de la distribution.

## 10. Paramètres de simulation

Les analyses sont définies notamment par :

- Le capital initial ;
- Les actifs sélectionnés ;
- Les pondérations ;
- L'horizon en séances de cotation ;
- Le niveau de confiance ;
- Le nombre de simulations.

Une graine pseudo-aléatoire fixe permet
de reproduire les simulations à paramètres,
données et environnement identiques.

## 11. Validation scientifique

La validation complète du modèle prévoit :

- La vérification de la convergence numérique ;
- L'analyse des paramètres GARCH ;
- L'analyse des résidus standardisés ;
- Le contrôle de la stabilité des simulations ;
- Le backtesting hors échantillon de la VaR ;
- L'évaluation de l'Expected Shortfall ;
- La comparaison avec des modèles de référence.

Ces procédures permettront d'évaluer la
pertinence statistique et prédictive du modèle.

La validation complète reste en cours.

## 12. Limites méthodologiques

La version actuelle présente plusieurs limites :

- Dépendance à la qualité des données historiques ;
- Incertitude liée à l'estimation des paramètres ;
- Hypothèse de stabilité des dépendances historiques ;
- Rééchantillonnage indépendant entre séances ;
- Absence de modélisation explicite du risque
  de liquidité ;
- Absence de prise en compte des frais de transaction ;
- Absence de modélisation du risque de change ;
- Absence de ventes à découvert ;
- Absence de rééquilibrage intermédiaire ;
- Couverture géographique actuellement limitée
  au marché sud-africain ;
- Possibilité de changements structurels du marché.

Les résultats sont exprimés dans la monnaie
locale du marché étudié.

## 13. Interprétation des résultats

Les estimations fournies par VeriLoss sont
conditionnelles aux données disponibles,
aux hypothèses du modèle et aux paramètres
de simulation sélectionnés.

Elles ne constituent ni une garantie contre
les pertes ni une prédiction certaine des
évolutions futures des marchés.

## 14. Références scientifiques

Bollerslev, T. (1986).
Generalized Autoregressive Conditional
Heteroskedasticity.
Journal of Econometrics, 31(3), 307-327.

Engle, R. F. (1982).
Autoregressive Conditional Heteroscedasticity
with Estimates of the Variance of United
Kingdom Inflation.
Econometrica, 50(4), 987-1007.

Barone-Adesi, G., Giannopoulos, K.,
and Vosper, L. (1999).
VaR without correlations for portfolios
of derivative securities.
Journal of Futures Markets, 19(5), 583-602.

Acerbi, C., and Tasche, D. (2002).
On the coherence of expected shortfall.
Journal of Banking & Finance, 26(7), 1487-1503.

Kupiec, P. H. (1995).
Techniques for Verifying the Accuracy of
Risk Measurement Models.
Journal of Derivatives, 3(2), 73-84.

Christoffersen, P. F. (1998).
Evaluating Interval Forecasts.
International Economic Review, 39(4), 841-862.
