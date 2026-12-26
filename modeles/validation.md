# Procédures de validation

## 1. Les actions codées
`controleur` tire au hasard au moins 10 actions, rouvre les images et compte les oublis sur un intervalle de deux minutes. L'accord entre deux codages suit `modeles/fiabilite.md`. Sans ce test, écrire « fiabilité du codage non mesurée ».

## 2. Les positions
Comparer 10 places lues à l'œil et suivies. Au-delà de 3 m d'écart, corriger le suivi. Regarder chaque vitesse signalée par `statistiques.py`.

## 3. Les calculs
```
python3 -m unittest discover tests
python3 outils/metriques.py verifier
```
Les tests couvrent : formules sur des cas connus, symétrie entre les deux équipes, bornes des pourcentages, accord avec `statistiques.py`, refus des valeurs inconnues, sortie réelle de chaque mesure déclarée « calculé ». Le match de test est fictif et ne sert à aucune conclusion.

## 4. Un modèle
1. Apprendre et évaluer sur des matchs différents.
2. Donner AUC, score de Brier et taux moyen prédit, à côté d'une prédiction sans modèle.
3. Mesurer sur une autre population avant de l'utiliser ailleurs.
4. Un modèle plus complexe remplace l'ancien seulement s'il fait mieux sur les matchs non vus.
5. Changer `version` à chaque réapprentissage. Deux versions ne se comparent pas.

Validation à notre niveau : dès 200 tirs codés, comparer buts et xG par tranche de 0,1. D'ici là, écrire « modèle non vérifié à notre niveau ».

## 5. Une mesure nouvelle
Définition, formule, données, limites et contre-exemple dans `modeles/metriques.csv` ; test sur un cas calculé à la main ; `metriques.py documenter` ; accord de l'entraîneur sur la définition. Statut « calculé » seulement si le test la voit sortir.

## 6. Une conclusion
Effectif, incertitude, contexte, contre-exemple, preuve vidéo, explication contraire. `controleur` rend BLOQUANT, À NUANCER ou OK. L'entraîneur statue.
