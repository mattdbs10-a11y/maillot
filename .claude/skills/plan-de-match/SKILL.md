---
name: plan-de-match
description: Construit un plan de match à partir du scouting, du modèle de jeu et de l'effectif disponible.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Réunis scouting, modèle de jeu, dernier bilan, effectif disponible, et les fiches de la mémoire pour le système adverse (`pep.py memoire`). Signale ce qui manque.
2. Propose **deux options** réellement différentes (par exemple : garder notre structure / s'adapter à leur sortie de balle), avec gain attendu, risque, coût d'apprentissage pour le groupe et condition d'échec. Recommande-en une. L'entraîneur choisit.
3. `redacteur` écrit le plan d'une page. Maximum 3 consignes nouvelles.
4. `controleur` vérifie que chaque consigne découle d'une observation.
5. Après le match, compare le plan et le réalisé dans `/analyse-match`.

Relie chaque intention à une mesure ou à une séquence, et choisis 3 indicateurs que `outils/analytique.py` ou la vidéo pourra vérifier après le match. Consulte `outils/boucle.py etat` : le plan ne contredit pas un objectif en cours sans le dire.
