---
name: bilan
description: Bilan d'évolution sur plusieurs matchs, collectif ou par principe de jeu.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Rassemble les matchs (`prive/matchs/`, sinon Drive). `pep.py verifier` sur chacun.
2. `analyste-donnees` contrôle d'abord la comparabilité (mêmes codes couverts, durée codée, questions, adversaires), puis `pep.py compter` sur l'ensemble. Moins de 3 matchs : pas de tendance.
3. `analyste-tactique` : ce qui s'installe, ce qui recule, ce qui dépend de l'adversaire. Relie aux séances réalisées sans affirmer de cause.
4. Confronte aux hypothèses des analyses passées : lesquelles étaient fausses ?
5. Trame `modeles/rapports/bilan.md`, `controleur`, `redacteur`. Termine par une décision proposée pour le cycle suivant.

**Boucle.** `outils/boucle.py bilan` donne l'évolution des mesures visées avant et après les séances réalisées ; `boucle.py comparer MESURE` suit une mesure. Reprends les refus tels quels. Demande à l'entraîneur de statuer sur les hypothèses et les objectifs, puis inscris sa réponse.
