---
name: analyse-avancee
description: Analyse avancée d'un match, collective et individuelle (xG, xT, espaces, pressing, réseau de passes, décisions, rôles, terrain 2D interactif). À utiliser quand l'entraîneur demande des mesures avancées, des cartes ou une lecture des espaces et des choix.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet. Lis `modeles/analytique.md`, `AGENTS.md` et `DATA_REQUIREMENTS.md`.

1. **Question.** Demande ce que l'entraîneur veut décider. Lance `outils/boucle.py etat`.
2. **Données.** Même dossier que `/statistiques`, étapes 1 à 3. Dis avant de calculer ce qui sera mesurable et ce qui manquera. Complète `qualificatifs.csv`, `moments.csv` et `mesures_annotees.csv` si la question le demande.
3. **Calcul.** `analyste-donnees` : `analytique.py calculer`, anomalies, relais vers `analyste-video`, correction dans les fichiers sources, recalcul. Puis `rejeu` et `rapport`.
4. **Lecture collective.** `analyste-tactique` : problèmes, hypothèses et explications contraires, inscrits dans la boucle.
5. **Lecture individuelle.** `analyste-individuel`, pour les joueurs demandés, avec le rôle confirmé par l'entraîneur.
6. **Vérification vidéo.** `analyste-video` répond aux relais, avec les séquences qui contredisent.
7. **Contrôle.** `controleur`, selon `modeles/validation.md`. Corrige ou retire chaque BLOQUANT.
8. **Remise.** `redacteur`, trames `collectif-avance.md` et `joueur-avance.md`. Livre le texte, `analytique.pdf` et `rejeu.html`. Dis la durée suivie, les réserves des modèles et ce qui est indisponible.
9. **Suite.** L'entraîneur classe les problèmes et statue. Propose `/seance`, puis importe le match avec `boucle.py match`.

Tout reste dans `prive/`. Toute publication d'une analyse tirée des modèles cite StatsBomb et reste non commerciale.
