# Habillage vidéo en mouvement

L'outil suit des joueurs, reconstruit le mouvement de la caméra et dessine **sur le terrain**. Il ne reconnaît ni les joueurs ni les numéros : on les pointe une fois, il les suit.

Installation : `pip install -r outils/requirements-habillage.txt` (et `ffmpeg`).

## Étapes

```
python3 outils/habillage.py preparer VIDEO DOSSIER --debut 12:30 --fin 12:40 --ancre 12:33
python3 outils/habillage.py image DOSSIER --t 12:33 --zone 0,500,900,1100
python3 outils/habillage.py suivre DOSSIER
python3 outils/habillage.py rendre DOSSIER --apercu
python3 outils/habillage.py rendre DOSSIER SORTIE.mp4 --controle-fait
```

`DOSSIER` se place dans `prive/`. L'extrait doit être continu, sans coupure ni zoom brutal, 30 secondes au plus.

## `reglage.json`

```json
{
 "equipes": {"N": {"nom": "Nous", "trace": "rouge"}, "A": {"nom": "Adversaire", "trace": "bleu"}},
 "terrain": [105, 68],
 "reperes": [[1075, 476, 52.5, 0], [1057, 1139, 52.5, 68]],
 "joueurs": [{"id": "A7", "equipe": "A", "pied": [574, 837], "nom": "n°7"}],
 "recalages": [{"t": "12:36.2", "id": "A7", "pied": [522, 835]}],
 "masques": [[0, 0, 900, 60]],
 "passages": [{"titre": "Le bloc s'étire", "texte": "", "effets": [{"type": "bloc", "equipe": "A"}]}]
}
```

- **reperes** : `[px, py, X, Y]`, point de l'image et sa place sur le terrain en mètres. X : longueur, depuis le but de gauche. Y : largeur, depuis la touche du fond. Il en faut au moins 4 non alignés, 6 à 12 conseillés, bien répartis.
- **joueurs** : pixels des pieds sur l'image d'ancrage. `nom` vide : pas d'étiquette.
- **recalages** : pieds d'un joueur perdu, à un autre instant.
- **masques** : logos et bandeaux incrustés, qui ne bougent pas avec la caméra.
- **trace** : couleur du tracé (rouge, bleu, jaune, blanc, orange, vert, violet), pas celle du maillot.

Points utiles d'un terrain de 105 x 68 m : ligne médiane (52.5, 0) et (52.5, 68) ; rond central et ligne médiane (52.5, 24.85) et (52.5, 43.15) ; angles de surface à gauche (16.5, 13.84) et (16.5, 54.16), à droite (88.5, 13.84) et (88.5, 54.16) ; angles de petite surface (5.5, 24.84), (5.5, 43.16), (99.5, 24.84), (99.5, 43.16) ; points de penalty (11, 34) et (94, 34).

## Passages

`debut`, `fin`, `vitesse` (0.2 à 1), `arrets` (`[{"t": "12:35", "duree": 3}]`), `panneau` (`haut` ou `bas`).

| Effet | Champs | Convient à |
|---|---|---|
| `anneau` | `joueurs` | désigner |
| `relier` | `joueurs` | alignement d'une ligne, triangle |
| `bloc` | `equipe`, `mesures` | compacité, longueur et largeur |
| `demi_espaces` | | occupation des couloirs intérieurs |
| `zone` | `points` en mètres | espace libre, zone de pressing |
| `phare` | `joueurs` | comportement d'un joueur |
| `trace` | `joueurs` | course, appel, repli |
| `fleche` | `de`, `vers` (joueur ou point) | passe possible, direction |
| `zoom` | `joueurs`, `facteur` | duel, prise d'information |

Chaque effet accepte `couleur`, sauf `bloc`.

## Limites

- Le suivi repose sur la couleur du maillot. Deux coéquipiers qui se croisent, un joueur masqué ou un panneau de même couleur peuvent le tromper **sans alerte** : `controle.jpg` se regarde toujours.
- `bloc` ne mesure que les joueurs suivis. Leur nombre est affiché : avec moins de dix, ce n'est pas le bloc entier.
- Les distances supposent les dimensions indiquées dans `terrain`. Ce sont des ordres de grandeur, pas des données GPS.
- Demi-espaces : bande entre le bord de la grande surface et celui de la petite. C'est une convention, modifiable avec `zone`.

## Décor de la couleur du maillot
`suivre` affiche « DÉCOR » quand des panneaux, un banc ou le public ont la couleur du maillot derrière un joueur. Son anneau peut alors glisser **sans être signalé perdu** : zoome sur lui toutes les 2 secondes et ajoute des recalages. Relancer `suivre` après une correction prend quelques secondes, car le calcul de caméra est gardé (`camera.npz`).
