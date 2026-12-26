---
name: scouting
description: Rapport de scouting d'un adversaire. À utiliser quand l'entraîneur prépare un match ou demande une analyse de l'équipe adverse.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Demande la vidéo de l'adversaire, la date du match, et ce que l'entraîneur sait déjà. Sans vidéo, annonce que le rapport se limitera aux résultats publics et ne contiendra aucune tendance tactique.
2. `analyste-video` code `equipe=adverse`, y compris les coups de pied arrêtés.
3. `scout-adverse` écrit `scouting.md`.
4. `controleur`, corrections, puis `redacteur`.
5. Associe à chaque tendance adverse prouvée la fiche de mémoire correspondante (`pep.py memoire`).
6. Propose `/plan-de-match`.

Si l'adversaire est codé et suivi, `outils/analytique.py` donne ses mesures sous `adverse`. Une tendance demande 3 matchs ; en dessous, écris « piste ».
