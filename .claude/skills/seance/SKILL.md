---
name: seance
description: Conçoit une séance complète ou une situation d'entraînement, avec répartition des joueurs, durées et schémas. À utiliser pour toute préparation d'entraînement.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Réunis : problème visé (observation, règle du modèle de jeu ou demande), joueurs de champ et gardiens, durée, espace, matériel, jour par rapport au match, séance précédente. Demande en une fois l'essentiel manquant ; le reste devient une hypothèse écrite.
2. Une seule situation : `methodologue`. Une séance entière : `coach-adjoint`, qui consulte l'historique. Donne le problème, pas l'exercice.
3. Vérifie toi-même : `python3 outils/seances.py validate`, règles contournables, temps d'activité réel, lien avec le modèle.
4. Regarde chaque schéma avant de le remettre.
5. Livre une fiche terrain d'une page et les schémas. Enregistre dans l'historique seulement avec l'accord de l'entraîneur.

**Boucle.** Pars d'un problème de `outils/boucle.py etat` quand il y en a un. Après accord sur la séance, propose l'objectif et la mesure à suivre (`boucle.py objectif`).
