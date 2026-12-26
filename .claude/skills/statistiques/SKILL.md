---
name: statistiques
description: Rapport statistique complet des deux équipes et de chaque joueur (possession, passes, tirs, duels, hauteurs, occupation, carte de chaleur, distance, sprints). À utiliser quand l'entraîneur demande des statistiques, des données de match ou des chiffres par joueur.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet. Lis `modeles/statistiques.md`.

1. **Cadrer.** `statistiques.py nouveau prive/matchs/<match>/statistiques`. Remplis `match.json`. Annonce ce qui sera mesurable selon la source : vidéo courte, match entier, export de tracking, GPS.
2. **Coder.** `analyste-video` écrit `evenements.csv` et `possessions.csv`. Au-delà de 10 minutes de jeu, plusieurs agents, chacun son intervalle et son dossier, puis fusion. N'inscris dans `evenements_couverts` que les intervalles codés en entier.
3. **Suivre.** Positions : export de tracking converti s'il existe, sinon `habillage.py` par extraits de 30 secondes au plus. Regarde chaque `controle.jpg` avant de continuer.
4. **Calculer.** `analyste-donnees` lance `calculer`, cherche les valeurs impossibles (vitesse, distance, total) et remonte à la cause dans les fichiers sources. Il ne corrige jamais un résultat.
5. **Contrôler.** `controleur` recode de lui-même un échantillon d'actions, puis relit le calcul. Tu corriges les BLOQUANTS dans les fichiers sources et tu recalcules.
6. **Rédiger.** `redacteur` écrit `textes.json`, sans nouveau chiffre, puis `rapport`. `controleur` relit le PDF.
7. **Remettre** `rapport.pdf`, `equipes.csv`, `joueurs.csv`. Dis la durée réellement mesurée et ce qui est « non mesurable ».

Pour aller plus loin que les totaux (espaces, pressing, xG, réseau, décisions, rôles) : `/analyse-avancee`, sur le même dossier.
