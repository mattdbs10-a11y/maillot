# Statistiques d'équipe et individuelles

`outils/statistiques.py` calcule. Aucun agent n'écrit un chiffre à la main. Tout vit dans `prive/matchs/<match>/statistiques/`.

## Deux sources
| Source | Donne | Vient de |
|---|---|---|
| Actions codées | passes, tirs, centres, duels, récupérations, possession | `analyste-video`, ou export d'un logiciel de codage converti |
| Positions | hauteur du bloc, occupation, carte de chaleur, distance, sprints | `outils/habillage.py suivre`, export de tracking, ou GPS pour le physique |

Sans la seconde, les mesures de position sont « non mesurables ». Sans la première, il n'y a ni passe ni tir. Rien n'est estimé à la place.

## Fichiers
- `match.json` : équipes, terrain en mètres, `periodes` (`nous_attaque` : gauche ou droite de l'image, à changer à la mi-temps), `evenements_couverts` (intervalles où **toutes** les actions sont codées), `roles` (`"nous:LD": "latéral droit"`), `physique_exclus` (`["nous:LD"]` : position utilisable, mais distance et sprints trop incertains), `individuel` (`["nous"]` : seuls nos numéros lus sont détaillés, l'adversaire reste collectif ; absent : tous les joueurs), `gardiens` (`["nous:1"]`, exclus de l'occupation et de la carte des joueurs de champ), `equipes.nous.couleur` (`"#1f3a7a"`, facultatif : couleur du maillot dans le rapport), `regles`.
- `evenements.csv` : `id,t,t_fin,equipe,joueur,type,resultat,destinataire,adversaire,x,y,x2,y2,visibilite,note`
  - `equipe` : `nous` ou `adverse`. `joueur` : numéro lu ; sinon un repère, jamais un numéro supposé.
  - `passe`, `centre` : `reussi`, `rate`, `non_visible`. `tir` : `cadre`, `non_cadre`, `contre`, `non_visible`. `duel` : `gagne`, `perdu`, `non_visible`, écrit une seule fois. `recuperation`, `perte` : vide.
  - Mètres : x de 0 (gauche de l'image) à 105, y de 0 (touche du fond) à 68. Vides si le joueur est suivi : sa position est reprise.
- `possessions.csv` : `debut,fin,equipe` ; `aucune` pour un ballon disputé ou libre.
- `positions.csv` : `t,equipe,joueur,x,y`, créé par `positions`.
- `physique.csv`, facultatif : `equipe,joueur,distance_m,sprints,source`. Une mesure GPS remplace l'estimation vidéo.
- `textes.json`, écrit par `redacteur` : `sous_titre`, `avertissement`, `essentiel` (liste), `equipes` (`nous`, `adverse`), `joueurs` (`"nous:7"`), `limites`, `questions`.

## Définitions par défaut (réglables dans `regles`)
- Passe longue : plus de 25 m. Courte : 25 m ou moins. Seuil choisi par l'entraîneur, modifiable pour un match : `"regles": {"passe_longue_m": 30}` dans `match.json`.
- Vers l'avant ou l'arrière : au moins 2 m gagnés ou perdus. Entre les deux : latérale.
- Hauteur : distance à son propre but. Bloc : moyenne des joueurs de champ, avec au moins 8 joueurs suivis.
- Hauteur de possession : point de départ des passes, centres et tirs.
- Sprint : au moins 25 km/h pendant 1 s.
- Ballon gagné : une seule ligne par ballon. Passe adverse coupée : `interception`. Ballon pris dans les pieds : `tacle`. Autre ballon récupéré : `recuperation`. Deux lignes pour un même ballon gonflent la note défensive.
- Duel : deux adversaires au contact, ballon jouable par les deux. Une pression sans contact n'en est pas un. Gagné : le joueur garde ou prend le ballon, ou son équipe en a le contrôle juste après. Définition proposée, à valider par l'entraîneur.
- Perte : l'adversaire prend un contrôle établi. Un ballon simplement disputé n'est pas une perte.
- Possession : elle dure jusqu'au contact adverse, passe ratée comprise.
- Occupation : répartition des joueurs de champ entre les trois tiers, vus dans leur sens d'attaque.

Changer une définition interdit la comparaison avec les matchs déjà calculés.

Mesures avancées sur le même dossier : `modeles/analytique.md`.

## Commandes
```
python3 outils/statistiques.py nouveau   DOSSIER
python3 outils/statistiques.py positions DOSSIER SUIVI_1 SUIVI_2@40.6
python3 outils/statistiques.py calculer  DOSSIER
python3 outils/statistiques.py rapport   DOSSIER
```
`@40.6` décale un suivi dont la vidéo ne commence pas au même temps que les actions. Pour nommer un joueur suivi, ajoute `"numero": "7"` à sa ligne de `reglage.json`. Un joueur sans numéro devient `?1`, `?2`...

## Contrôles avant de croire un chiffre
1. Un joueur signalé DÉCOR par `suivre` se vérifie toutes les 2 secondes, avec un `recalage` à chaque écart. Si l'anneau dérive encore entre deux recalages, inscris-le dans `physique_exclus`.
2. « À VÉRIFIER » signale une vitesse tenue au-dessus de 26 km/h : souvent deux joueurs échangés par le suivi. Regarde l'image avant d'annoncer un sprint.
3. Compare les positions estimées à l'œil par `analyste-video` et celles du suivi : plus de 3 m d'écart, une des deux est fausse.
4. « DÉSACCORD » à un raccord : deux numéros différents au même endroit. À trancher à l'image.

## Limites
- Un joueur sans numéro lu peut apparaître deux fois si la vidéo est coupée : rien ne prouve que c'est le même.
- Un seul match, un extrait : aucune conclusion sur le niveau d'une équipe ou d'un joueur.
- Un suivi vidéo se fait par extraits de 30 secondes au plus, avec contrôle à l'image. Il ne couvre pas 90 minutes : pour un match entier, demander l'export de tracking de la caméra ou le GPS.
- Les distances vidéo sont des estimations. Ne pas les comparer à un GPS.
- Hors champ, un joueur n'est pas mesuré : ses chiffres portent sur le temps suivi.
- Les valeurs par match ou pour 90 minutes ne se déduisent pas d'un extrait.
