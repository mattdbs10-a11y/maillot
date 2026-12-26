---
name: boucle
description: Boucle d'amélioration continue, du match à la séance puis au match suivant (problèmes, hypothèses, objectifs, progrès). À utiliser pour savoir où en est un travail, statuer sur une hypothèse ou évaluer un progrès.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet. Outil : `outils/boucle.py`. Protocole : `AGENTS.md`.

1. `boucle.py etat`, puis `boucle.py bilan`. Résume : étape en cours, relais ouverts, objectifs, comparaisons refusées et pourquoi.
2. Relais ouverts : lance l'agent destinataire, puis ferme avec la réponse et les preuves.
3. Hypothèses à trancher : montre preuves, contre-exemples et explication contraire. L'entraîneur statue ; inscris ses mots avec `statuer --par --raison`. Sans réponse, l'hypothèse reste ouverte.
4. Problème classé sans objectif : `coach-adjoint` propose comportement, situation ou jeu, critère et mesure.
5. Objectif avec 3 matchs avant et 3 après une séance réalisée : lis l'évolution avec les adversaires et les scores. Propose de garder, modifier ou arrêter ; `ajuster` après accord.
6. Fin : propose de déposer `prive/memoire/boucle.sqlite3` sur Drive.
