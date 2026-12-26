# PEP Football Intelligence

Une équipe de neuf agents Claude Code pour l'analyse de match, le scouting, les rapports individuels et l'entraînement.

**Ce dépôt est public : il contient la méthode et les outils, jamais les données d'équipe.** Celles-ci restent dans `prive/` (ignoré par Git) et dans un dossier Google Drive privé.

## Démarrer

Ouvre le dépôt dans Claude Code, puis :

1. `/referentiel` : valider le modèle de jeu, 3 à 5 principes à la fois.
2. `/analyse-match` : avec une vidéo et la fiche du match.
3. `/analyse-relance`, `/analyse-pressing`, `/analyse-transitions` : un thème précis.
4. `/scouting`, `/plan-de-match` : préparer l'adversaire.
5. `/joueur`, `/presentation-joueurs`, `/playlist` : accompagner les joueurs. `/habillage` : vidéo avec tracés en mouvement, sur demande (`modeles/habillage.md`). `/statistiques` : rapport chiffré des deux équipes et de chaque joueur (`modeles/statistiques.md`). `/analyse-avancee` : espaces, pressing, xG, réseau, décisions, rôles et terrain 2D interactif (`modeles/analytique.md`). Note individuelle sur 10 (PFPI) : `modeles/pfpi.md`.
6. `/seance`, `/microcycle`, `/adapter-seance`, `/debrief-seance`, `/memoire-seances`, `/diagramme-papier`, `/analyse-gps` : entraîner, avec le coach adjoint.
7. `/bilan` : évolution sur plusieurs matchs. `/rapport` : rapport illustré, notre équipe ou une autre. `/bilan-mensuel` : évolution de nos joueurs. `/boucle` : du problème vu en match à la séance, puis au match suivant.
8. `/direct` : pendant un match, décrire le problème (« ils sortent à trois, on ne les presse pas ») et recevoir une réponse de quatre lignes tirée de la mémoire tactique.

Sur Mac : voir `modeles/installation-mac.md`. Avant de se fier aux comptages : `modeles/fiabilite.md`.

## Comment les agents évitent d'inventer

- Chaque affirmation cite une séquence datée (`[O12]`) ; `outils/pep.py` vérifie que la référence et l'horodatage existent.
- Les comptages sont calculés par le programme, pas par un agent. « 4 sur 9 » n'apparaît que si toutes les opportunités de l'intervalle ont été relevées.
- Seul l'entraîneur valide une observation.
- Un agent contradicteur relit tout avant remise.

Limite principale : les agents voient des images fixes, pas le mouvement. Les séquences décisives doivent être revues en vidéo par l'entraîneur.

## Documents

`AGENTS.md`, `METRICS_DICTIONARY.md`, `FOOTBALL_DATA_MODELS.md`, `DATA_REQUIREMENTS.md`, `TACTICAL_FRAMEWORK.md`, `IMPLEMENTATION_STATUS.md`, `ROADMAP.md`.

Les modèles (xG, xT, xPass) sont appris sur [StatsBomb Open Data](https://github.com/statsbomb/open-data), pour un usage non commercial. Ils viennent du football professionnel adulte et n'ont pas été vérifiés à d'autres niveaux.

## Technique

Python 3.11+ et ffmpeg. Vue 2D optionnelle : [pitch-replay](https://github.com/Sujar-Henry/pitch-replay) (MIT), voir `modeles/pitch-replay.md`.

Tests : `python3 -m unittest discover tests`
