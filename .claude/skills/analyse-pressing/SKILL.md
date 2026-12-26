---
name: analyse-pressing
description: Analyse du pressing, collectif ou adverse (déclencheurs, synchronisation, couverture). À utiliser pour le pressing et la hauteur du bloc.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

Codes : DEF_01, DEF_02, DEF_03, DEF_04, DEF_05. Lis leurs critères dans le dictionnaire.

1. **Fixer avant de coder** : déclencheurs du modèle de jeu, zone du terrain concernée, repère de compacité. Note ces choix dans l'analyse. Ne les change pas en cours de route.
2. **Coder toutes les opportunités** avec `analyste-video` sur des intervalles choisis par l'entraîneur, ou à défaut 15 minutes réparties sur le match. Déclare-les dans `couverture.csv`. Réutilise les observations existantes du match.
3. **Observer sur chaque séquence** : déclencheur, premier presseur et angle de course, fermeture des appuis, distance de la deuxième ligne, couverture en profondeur, sortie adverse.
4. `analyste-donnees` lance `pep.py compter`. `analyste-tactique` écrit `analyse-pressing.md` avec la trame `modeles/rapports/theme.md`, en comparant les réussites aux échecs. Question directrice : le pressing est-il battu par le premier presseur, par la deuxième ligne, ou parce que le déclencheur était mauvais ?
5. `controleur`, corrections, remise. Propose `/playlist` (2 réussites, 2 échecs) et `/seance`.

Avec des positions suivies, ajoute `outils/analytique.py` : délai, angle, distance au porteur, synchronisation, PPDA, sorties de pression. Une pression y est une proximité ; le déclencheur et la consigne se lisent en vidéo.
