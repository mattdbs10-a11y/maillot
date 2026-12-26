# Données nécessaires

Dossier d'un match : `prive/matchs/<match>/statistiques/`. Le format de base est décrit dans `modeles/statistiques.md` ; cette page dit ce que chaque donnée débloque.

## Ce que donne une vidéo seule

| Source | Débloque | Reste hors d'atteinte |
|---|---|---|
| Actions codées (`evenements.csv`, `possessions.csv`) | possession, progression, réseau de passes, xG, xT, PPDA, transitions simples | pressions, lignes cassées, espaces |
| Positions suivies (`positions.csv`) | structure, contrôle du terrain, supériorités, pressing, courses, options de passe, distances estimées | accélérations fines, joueurs hors champ |
| Relevés à la main (`mesures_annotees.csv`, `qualificatifs.csv`) | orientation, prises d'information, marquage, coups de pied arrêtés | ce que l'image ne montre pas |
| GPS (`physique.csv`) | distances et sprints mesurés ; une mesure GPS remplace l'estimation | tactique |

Une caméra qui suit le ballon ne montre pas toujours les 22 joueurs. Les mesures de structure demandent au moins 8 joueurs de champ visibles et donnent le nombre d'instants utilisés. Aucun outil ne suit le ballon à l'image : sa place est reconstruite entre deux actions codées.

## Fichiers facultatifs

**`qualificatifs.csv`** (`id,cle,valeur`) précise une action de `evenements.csv`.

| Clé | Valeurs |
|---|---|
| `pression`, `haute`, `profondeur`, `retrait`, `aerien`, `pied_faible`, `grosse_occasion`, `zone_visee`, `decisive`, `relais` | `oui`, `non` |
| `corps` | `pied_droit`, `pied_gauche`, `tete`, `autre` |
| `cpa` | `corner`, `coup_franc`, `coup_franc_direct`, `penalty`, `touche`, `six_metres`, `engagement` |
| `orientation` | `ouverte`, `fermee` |
| `marquage` | `zone`, `individuel`, `mixte` |
| `premier_contact`, `second_ballon` | `nous`, `adverse` |
| `touches`, `lignes`, `elimines`, `scans_avant`, `scans_apres`, `cadre_y`, `cadre_z` | nombre |

`cadre_y` et `cadre_z` : point d'arrivée du tir dans le but, en mètres. Une clé ou une valeur inconnue arrête le calcul.

**`moments.csv`** (`t,type,equipe,detail`) : `remplacement`, `changement_tactique`, `carton_rouge`, `score_initial` (détail `1-0`, pour un extrait qui ne commence pas à 0-0).

**`mesures_annotees.csv`** (`cle,equipe,joueur,valeur,n,note`) : uniquement les mesures de statut « annotation » du dictionnaire. `n` est le nombre de séquences vues ; `note` cite les preuves.

**`match.json`**, clés facultatives : `postes` (`{"nous:7": "AIL"}`, pour le PFPI : GB, DC, LAT, MDC, MC, MOC, AIL, BU), `gardiens` (`["nous:1"]`), `minutes` (`{"nous:7": 90}`, minutes jouées pendant la partie codée du match), `duree_officielle_min` (`90` quand la vidéo a perdu ses temps morts : `minutes` est alors donné en minutes officielles, comme les repères du PFPI), `roles` (`{"nous:6": "holding_midfielder"}`), `analytique` (seuils propres au match).

**Notre équipe** : `mon_equipe` (`true` ou `false`) et `effectif` (`{"7": "J07", "14": null}`, `null` pour un joueur non suivi) dans `match.json` ; liste des joueurs dans `prive/referentiel/mon-equipe.json`, modèle `modeles/mon-equipe.json`. Sans ces clés, le match n'entre pas dans la mémoire des joueurs.

## Seuils réglables (`analytique` dans `match.json`)

| Clé | Défaut | Sens |
|---|---|---|
| `rayon_pression_m` | 3 | distance au porteur qui compte comme une pression |
| `fenetre_transition_s` | 5 | durée de la réaction à la perte |
| `fenetres_recuperation_s` | 3, 5, 8, 10 | délais de récupération comptés |
| `fenetre_contre_attaque_s` | 15 | durée d'une contre-attaque |
| `minutes_par90` | 45 | temps de jeu minimal avant une valeur pour 90 minutes |
| `zones_vitesse_kmh` | 7 ; 14 ; 19,8 ; 25,2 | zones de vitesse |
| `acceleration_ms2`, `deceleration_ms2` | 2,5 ; -2,5 | seuils |
| `option_probabilite` | 0,7 | chance de réussite qui fait d'une passe une solution |
| `course_kmh` | 14,4 | vitesse d'une course |
| `joueurs_mini` | 8 | joueurs de champ visibles pour lire une structure |

Changer un seuil interdit la comparaison avec les matchs déjà calculés. `boucle.py` refuse ces comparaisons. Ces seuils sont des conventions à valider par l'entraîneur.

## Effectifs minimaux

| Résultat | Minimum |
|---|---|
| Pourcentage | 10 cas ; en dessous, « 3 sur 7 » |
| Tendance entre matchs | 3 matchs comparables |
| Effet d'un travail | 3 matchs avant et 3 après une séance réalisée |
| Valeur pour 90 minutes | 45 minutes jouées |
| Score de rôle, percentile | 10 joueurs de référence, même poste, même niveau, même méthode |
| Joueurs proches | 450 minutes par joueur |

## Pour aller plus loin

1. Caméra fixe et large, 22 joueurs visibles : structure et pressing sur tout le match.
2. Export de tracking de la caméra : positions complètes sans suivi manuel.
3. GPS à 10 Hz ou plus : charge, accélérations, sprints comparables.
4. Dix matchs codés de la même façon : tendances, références internes, premières familles de séquences.
