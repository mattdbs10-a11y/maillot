---
name: analyse-relance
description: Analyse des sorties de balle face au pressing adverse. À utiliser pour la relance, la construction ou la première ligne de pression.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

Codes : OFF_01, OFF_03, OFF_05, OFF_07, OFF_08. Lis leurs critères dans le dictionnaire.

1. **Fixer avant de coder** : début (sol ou main du gardien, récupération basse contrôlée) et fin (ligne franchie, perte, jeu long) d'une sortie de balle. Note ces choix dans l'analyse. Ne les change pas en cours de route.
2. **Coder toutes les opportunités** avec `analyste-video` sur des intervalles choisis par l'entraîneur, ou à défaut 15 minutes réparties sur le match. Déclare-les dans `couverture.csv`. Réutilise les observations existantes du match.
3. **Observer sur chaque séquence** : nombre de joueurs adverses engagés, notre structure de départ, homme libre visible, partenaires proches et entre les lignes, jeu long choisi ou subi si l'image permet de trancher.
4. `analyste-donnees` lance `pep.py compter`. `analyste-tactique` écrit `analyse-relance.md` avec la trame `modeles/rapports/theme.md`, en comparant les réussites aux échecs. Question directrice : quand la sortie échoue, le problème est-il la structure, l'accès au joueur libre, le choix ou l'exécution ?
5. `controleur`, corrections, remise. Propose `/playlist` (2 réussites, 2 échecs) et `/seance`.

Avec des positions suivies, ajoute `outils/analytique.py` : solutions disponibles, lignes cassées, supériorité autour du ballon, réseau de passes. Vues utiles dans `rejeu.html` : options au moment de la passe, contrôle du terrain.
