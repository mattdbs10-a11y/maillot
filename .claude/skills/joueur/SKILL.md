---
name: joueur
description: Rapport individuel d'un joueur, fondé sur des séquences datées. À utiliser pour une évaluation, un entretien ou un plan de progression.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Précise le joueur, l'usage (staff, entretien, parents) et les matchs disponibles. Tout reste dans `prive/joueurs/<id>/`.
2. `analyste-video` complète le codage s'il y a moins de 10 séquences où le joueur est identifié avec certitude. Si ce seuil n'est pas atteint, intitule le document « premières observations ».
3. `analyste-individuel`, puis `controleur`.
4. Reprends les notes de l'entraîneur telles quelles ; n'en invente aucune. La seule note calculée est le PFPI (`outils/indice.py noter`, `modeles/pfpi.md`).
5. Playlist individuelle avec `pep.py playlist --ids`.

Ne publie jamais ce rapport sur le site du dépôt.

**Données avancées.** Si `analytique.json` existe : `outils/roles.py profil`, trame `modeles/rapports/joueur-avance.md`. Objectif retenu avec l'entraîneur : `outils/boucle.py objectif ... --joueur nous:J06`.

**Fiche illustrée.** `outils/fiche.py joueur DOSSIER nous:6`, textes par `redacteur` (`/rapport`). Évolution d'un de nos joueurs : `/bilan-mensuel`.
