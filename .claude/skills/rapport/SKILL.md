---
name: rapport
description: Rapport illustré par le rédacteur après une analyse, en séparant notre équipe des autres équipes. À utiliser pour obtenir un rapport de match, une fiche joueur ou une fiche d'équipe avec schémas et graphiques.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet. Arguments possibles : `nous`, `autre`, un numéro de joueur, `joueur` pour la version à lui remettre.

1. **Quelle équipe ?** `python3 outils/fiche.py statut DOSSIER`. Clé absente : demande à l'entraîneur, puis écris `"mon_equipe": true` ou `false` dans `match.json`. Notre équipe est toujours du côté « nous ».
2. **Données.** `analytique.json` doit exister. Sinon, `/analyse-avancee` d'abord.

**Notre équipe**
3. `prive/referentiel/mon-equipe.json` doit exister (modèle : `modeles/mon-equipe.json`). Relie les numéros du match aux joueurs (`effectif`) et renseigne `minutes`.
4. `fiche.py equipe`, puis `fiche.py joueur` pour les joueurs demandés. `analyste-individuel` fournit le fond, `redacteur` écrit `fiches/textes.json`.
5. `controleur`, corrections, nouvelle production des fiches.
6. Note individuelle : `analyste-donnees` lance `indice.py noter DOSSIER` (`modeles/pfpi.md`), `redacteur` complète, `controleur` vérifie. Document du staff.
7. `boucle.py match` : la performance et la note de chaque joueur entrent en mémoire. Dis combien de joueurs ont été enregistrés.

**Autre équipe**
3. `fiche.py equipe`. Fiches individuelles seulement si l'entraîneur les demande, par numéro et poste.
4. `redacteur` écrit sous l'angle : menaces, faiblesses, piste pour notre plan. `controleur`.
5. Rien n'entre dans la mémoire longue.

Remets les PDF. Tout reste dans `prive/`. Dis la durée codée, ce qui est estimé et ce qui manque.
