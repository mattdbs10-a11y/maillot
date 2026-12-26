---
name: bilan-mensuel
description: Rapport mensuel d'évolution de nos joueurs, avec courbes et textes, depuis la mémoire des matchs. À utiliser en fin de mois ou quand l'entraîneur demande la progression d'un joueur de son équipe.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet. Réservé à notre équipe. Arguments : un joueur (`J07`) ou `tous`, et un mois (`2027-01`) ; par défaut, tous et le dernier mois terminé.

1. `prive/` vide : rapatrie `boucle` et `mon-equipe` depuis Drive. `python3 outils/boucle.py etat`.
2. Matchs du mois joués mais non enregistrés : liste-les et demande s'il faut les analyser d'abord.
3. `python3 outils/fiche.py mois tous 2027-01` : premier jet avec les courbes.
4. `analyste-individuel` : pour chaque joueur, ce qui bouge, la séquence qui le montre, l'explication contraire. `coach-adjoint` : objectif du mois suivant, lié aux séances réalisées.
5. `redacteur` : `prive/joueurs/<id>/mois-2027-01.json`, puis relance la commande. Version à remettre au joueur : `--public joueur`.
6. `controleur` ouvre chaque PDF. Corrige.
7. Remets à l'entraîneur. Rien n'est envoyé aux joueurs ou aux parents sans son accord. Propose le dépôt sur Drive.

La version staff montre la note PFPI de chaque match, seulement entre matchs notés avec le même repère. La version joueur ne la montre pas.

Moins de 3 matchs comparables ce mois-ci ou avant : le bilan décrit, il ne parle pas d'évolution.
