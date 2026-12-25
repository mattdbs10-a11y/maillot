# PEP Football Intelligence

Une équipe de huit agents Claude Code pour l'analyse de match, le scouting, les rapports individuels et l'entraînement.

**Ce dépôt est public : il contient la méthode et les outils, jamais les données d'équipe.** Celles-ci restent dans `prive/` (ignoré par Git) et dans un dossier Google Drive privé.

## Démarrer

Ouvre le dépôt dans Claude Code, puis :

1. `/referentiel` : valider le modèle de jeu, 3 à 5 principes à la fois.
2. `/analyse-match` : avec une vidéo et la fiche du match.
3. Ensuite : `/scouting`, `/plan-de-match`, `/joueur`, `/seance`, `/bilan`.

## Comment les agents évitent d'inventer

- Chaque affirmation cite une séquence datée (`[O12]`) ; `outils/pep.py` vérifie que la référence et l'horodatage existent.
- Les comptages sont calculés par le programme, pas par un agent.
- Seul l'entraîneur valide une observation.
- Un agent contradicteur relit tout avant remise.

Limite principale : les agents voient des images fixes, pas le mouvement. Les séquences décisives doivent être revues en vidéo par l'entraîneur.

## Technique

Python 3.11+ et ffmpeg. Vue 2D optionnelle : [pitch-replay](https://github.com/Sujar-Henry/pitch-replay) (MIT), voir `modeles/pitch-replay.md`.

Tests : `python3 -m unittest discover tests`
