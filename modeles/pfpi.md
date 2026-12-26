# PFPI : note individuelle sur 10

Indice défini par l'entraîneur. Réglages : `modeles/pfpi.json`. Calcul : `outils/indice.py`. Document du staff.

```
python3 outils/indice.py noter DOSSIER            # toute notre équipe : pfpi.json et une fiche PDF par joueur noté
python3 outils/indice.py noter DOSSIER nous:7
python3 outils/indice.py calibrer --par "Nom"     # repères de notre équipe, après accord de l'entraîneur
```

## Poids (%), fixés par l'entraîneur
| Poste | Technique | Offensive | Défensive | Collective | Athlétique | Tactique | Décision |
|---|---|---|---|---|---|---|---|
| GB | 25 | 5 | 50 | 10 | 0 | 5 | 5 |
| DC | 25 | 10 | 40 | 10 | 5 | 5 | 5 |
| LAT | 25 | 20 | 25 | 10 | 10 | 5 | 5 |
| MDC | 30 | 15 | 25 | 15 | 5 | 5 | 5 |
| MC | 30 | 20 | 15 | 20 | 5 | 5 | 5 |
| MOC, AIL | 30 | 35 | 10 | 10 | 5 | 5 | 5 |
| BU | 25 | 45 | 5 | 10 | 5 | 5 | 5 |

Mentions : 9 exceptionnelle, 8 excellente, 7 bonne, 6 satisfaisante, 5 moyenne, 4 insuffisante, en dessous très insuffisante.

## Contenu des dimensions (proposé, à valider par l'entraîneur)
- **Technique** : réussite de passe par rapport à la difficulté, pertes pour 100 ballons, passes longues, dribbles.
- **Offensive** : danger créé par la passe, passes progressives, passes avant un tir, occasions obtenues, ballons dans la surface, buts et passes décisives.
- **Défensive** : ballons gagnés et dégagements pour 100 passes adverses, fautes. Gardien : arrêts, buts évités (point d'arrivée des tirs nécessaire).
- **Collective** : part des passes de l'équipe reçues, utilité des zones de réception, participation aux actions qui mènent à un tir.
- **Athlétique** : distance, haute vitesse, sprints, avec au moins 20 minutes suivies.
- **Tactique** : temps où le joueur est une solution, équilibre préventif, disponibilité entre les lignes. **Décision** : écart avec la meilleure solution du modèle.

## Calcul
1. Chaque statistique est ramenée au temps de jeu ou aux occasions. Peu d'occasions : elle est rapprochée du repère.
2. Elle est située parmi les matchs de joueurs au même poste. La médiane vaut 6 ; un écart-type vaut 2 points.
3. La note d'une dimension est située de la même façon, si au moins la moitié de ses indicateurs (en poids) existe.
4. Moyenne pondérée des dimensions disponibles. Le poids des autres est réparti.

**Pas de note** si : moins de 45 minutes codées ; moins de 20 ballons (sauf GB) ; une dimension essentielle manque (Technique, Offensive, Défensive ; GB : Technique, Défensive) ; moins de 70 % du poids mesuré. Ces seuils sont proposés.

## Repère
- **Aujourd'hui, professionnel et provisoire** : 480 matchs de Liga, Premier League, Serie A et Ligue 1, 2015-2016 (StatsBomb Open Data, usage non commercial, valeurs agrégées). Sur 80 autres matchs, la note moyenne va de 5,9 à 6,2 selon le poste et son écart-type de 1,2 à 1,4. Convertis au format de codage du projet, 39 de ces matchs donnent les mêmes statistiques et une moyenne de 5,8 à 6,3.
- Ce repère n'existe ni pour Athlétique, ni pour Tactique, ni pour Décision : elles restent vides ou jugées tant que nos propres matchs ne suffisent pas.
- **Ensuite, notre équipe** : dès 20 matchs-joueurs à un poste, `calibrer`. 6 devient alors la performance habituelle de notre équipe à ce poste. Refaire le calibrage déplace le 6 et cache un progrès collectif : une fois par saison au plus.
- Deux notes calculées avec des repères différents ne se comparent pas. La mémoire longue garde le repère de chaque note.

## Tactique et Décision jugées en vidéo
`DOSSIER/pfpi-jugements.json` : `{"nous:7": {"TII": {"note": 6.5, "preuves": ["O3", "O7", "E12"], "par": "analyste-tactique"}}}`. Trois séquences au moins. Les cinq autres dimensions viennent des statistiques et ne peuvent pas être jugées.

## Limites
- La note mesure surtout ce qui se fait avec le ballon ou pour le gagner. Un défenseur bien placé qui n'a rien à faire peut être sous-noté. Tactique et Décision ne pèsent que 10 %.
- Une équipe dominée donne des volumes offensifs faibles à tous. La note ne corrige ni l'adversaire ni la consigne.
- Une seule note est très variable : une tendance se lit sur trois matchs au moins avant et après, avec un point d'écart ou plus.
- Un codage incomplet abaisse la note sans que l'outil le voie : `evenements_couverts` ne contient que des périodes entièrement codées.
- La fiabilité du codage n'est pas mesurée.
