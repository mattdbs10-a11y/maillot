---
name: analyse-transitions
description: Analyse des réactions à la perte et à la récupération du ballon. À utiliser pour le contre-pressing, le repli et les contre-attaques.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

Codes : TRA_01, TRA_02, TRA_03. Lis leurs critères dans le dictionnaire.

1. **Fixer avant de coder** : délai du contre-pressing (6 secondes dans les anciens textes de l'entraîneur, à confirmer) et définition d'une perte (ballon contrôlé par l'adversaire). Note ces choix dans l'analyse. Ne les change pas en cours de route.
2. **Coder toutes les opportunités** avec `analyste-video` sur des intervalles choisis par l'entraîneur, ou à défaut 15 minutes réparties sur le match. Déclare-les dans `couverture.csv`. Réutilise les observations existantes du match.
3. **Observer sur chaque séquence** : structure **avant** la perte, nombre de joueurs proches du ballon, protection de l'axe et de la profondeur, première passe adverse, issue. À la récupération : première action et courses vers l'avant.
4. `analyste-donnees` lance `pep.py compter`. `analyste-tactique` écrit `analyse-transitions.md` avec la trame `modeles/rapports/theme.md`, en comparant les réussites aux échecs. Question directrice : la réaction dépend-elle de l'effort des joueurs, ou de la structure en place au moment de la perte ?
5. `controleur`, corrections, remise. Propose `/playlist` (2 réussites, 2 échecs) et `/seance`.

Avec des positions suivies, ajoute `outils/analytique.py` : rapport de force à la perte, délai de pression, resserrement, équilibre préventif, danger de la perte. Peu de pertes par extrait : donne l'effectif brut.
