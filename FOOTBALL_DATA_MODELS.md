# Modèles

Un modèle = un fichier de `modeles/appris/` (poids, version, évaluation) et une fonction de `outils/moteur.py`, sans interface. Régressions logistiques et grilles : chaque poids se lit. Réapprendre : `python3 outils/entrainer.py DOSSIER_DONNEES DECOUPE.json`.

## Réserve à lire d'abord

Les modèles ont été appris sur des **hommes adultes professionnels** : 480 matchs de Liga, Premier League, Serie A et Ligue 1, saison 2015-2016. **Aucun n'a été vérifié en U17, U19 ou niveau régional.** Ils servent à comparer des situations entre elles, pas à dire combien de buts une équipe de notre niveau devait marquer.

## Performance mesurée sur des matchs jamais vus

AUC : 0,5 = hasard, 1 = parfait. Brier : plus bas = mieux, à comparer à la colonne « sans modèle ».

| Modèle | n (championnats) | AUC championnats | AUC Mondial H 2022 | AUC Mondial F 2023 | Brier | Brier sans modèle | Avis |
|---|---|---|---|---|---|---|---|
| xG | 1 988 | 0,778 | 0,783 | 0,747 | 0,078 | 0,086 | utilisable pour comparer |
| xG avec défenseurs et gardien | 1 988 | 0,804 | 0,813 | 0,779 | 0,074 | 0,086 | meilleur, si les positions sont vues |
| xG après tir cadré | 615 | 0,751 | 0,769 | 0,778 | 0,178 | 0,214 | peu de cas par match |
| Réussite de passe (xPass) | 68 938 | 0,852 | 0,872 | 0,836 | 0,123 | 0,173 | solide |
| Conservation 5 s | 138 017 | 0,628 | 0,654 | 0,617 | 0,186 | 0,192 | **faible** |
| VAEP simplifié, marquer | 138 428 | 0,726 | 0,737 | 0,760 | 0,0091 | 0,0092 | **gain faible** |
| VAEP simplifié, encaisser | 138 428 | 0,612 | 0,655 | 0,631 | 0,0015 | 0,0015 | **aucun gain visible sur le Brier** |

- xPass avec positions adverses : AUC 0,896 et Brier 0,066 contre 0,095, sur 17 831 passes de l'Euro 2021. Appris sur un autre jeu de données que les lignes ci-dessus : les AUC ne se comparent pas entre elles.
- xG sur le Mondial féminin 2023 : 11,0 % de buts prédits, 7,7 % réels. Le modèle y surestime les occasions.
- xT, grille de 16 × 12 zones : corrélation avec la grille calculée sur d'autres matchs, 0,997 (Mondial H 2022) et 0,991 (Mondial F 2023).
- Danger d'une perte selon le lieu : corrélation 0,928 et 0,968.
- Biais connu : le lieu d'arrivée d'une passe ratée est celui de l'interception, pas celui visé. Une passe longue coupée tôt compte donc comme une passe courte ratée.

## Modèles calculés sans apprentissage

| Modèle | Principe | Limite |
|---|---|---|
| Contrôle du terrain | qui arrive le premier, avec vitesse et temps de réaction ; paramètres usuels, non calés sur nos joueurs | orientation ignorée ; gardien absent du suivi |
| Voronoï | zone la plus proche de chacun | géométrie, pas une probabilité |
| Valeur d'une passe | xPass × xT gagné − (1 − xPass) × (menace perdue + danger de la perte) | mêmes réserves que xT et xPass |
| Options de passe | valeur de chaque partenaire visible | suppose que le joueur voit tout |
| Valeur d'action PEP | xT gagné, menace perdue et danger de la perte | ce n'est **pas** l'OBV de StatsBomb |
| Conduites reconstruites | déplacement du joueur entre sa réception et son action suivante | dépend du suivi |
| Fantôme moyen | place moyenne du joueur par phase | ce n'est **pas** du ghosting appris sur une équipe de référence |
| Réseau de passes | centralités, triangles, communautés (Newman) | instable sous une trentaine de passes |
| Structure lue | lignes selon la hauteur des joueurs | forme instantanée, pas le système |

## Ce qui n'existe pas ici

LSTM, Transformers, réseaux de graphes, apprentissage par imitation, familles de structures ou de pressing, xT et xG évités : aucun n'est simulé. `IMPLEMENTATION_STATUS.md` dit la donnée qui manque à chacun. Les bibliothèques de gradient boosting ne sont pas ajoutées : elles devront d'abord battre la régression sur des matchs non vus.

## Source et licence

Données d'apprentissage : [StatsBomb Open Data](https://github.com/statsbomb/open-data). **Usage non commercial**, sans redistribution des données. Le dépôt ne contient que des coefficients agrégés. Toute publication d'une analyse tirée de ces modèles doit citer StatsBomb comme source et afficher son logo.
