---
name: debrief-seance
description: Débriefe une séance qui a eu lieu et met à jour l'historique. À utiliser après un entraînement.
---
1. Charge la séance prévue : `python3 outils/seances.py show ID`.
2. Demande en une fois : date, joueurs présents, durée réelle, blocs faits ou modifiés, ce qui a été vu, difficultés, priorité suivante. Accepte une réponse dictée et brève.
3. Sépare ce que l'entraîneur a vu et son interprétation. Compare prévu et réalisé. Un ressenti d'effort n'est noté que s'il a été recueilli.
4. Montre le texte. Après accord : `status: completed`, champ `actual` rempli, `python3 outils/seances.py save FICHIER`.
5. Propose une suite : garder, simplifier, complexifier ou changer de problème.
6. Rappelle de déposer l'historique sur Drive.

Relie la séance à son objectif dans `outils/boucle.py etat`. Une séance réalisée ouvre l'évaluation ; elle ne prouve aucun progrès.
