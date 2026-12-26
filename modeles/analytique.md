# Analyse avancée : mode d'emploi

Même dossier que `/statistiques` (`modeles/statistiques.md`). Données facultatives et seuils : `DATA_REQUIREMENTS.md`. Définitions : `METRICS_DICTIONARY.md`.

```
python3 outils/analytique.py calculer DOSSIER   # analytique.json, analytique.csv
python3 outils/analytique.py rapport  DOSSIER   # analytique.html, analytique.pdf
python3 outils/analytique.py rejeu    DOSSIER   # rejeu.html, 151 vues filtrables
python3 outils/metriques.py  chercher pressing  # définition, statut, limites
python3 outils/roles.py      liste | probables DOSSIER | profil DOSSIER nous:6 ROLE
python3 outils/boucle.py     etat
```

## Fiches illustrées
`outils/fiche.py joueur|equipe|mois` produit des pages PDF à schémas. Dans la fiche d'un match, le bord du cercle est la plus haute valeur de l'équipe ce jour-là, pas un percentile. Dans le bilan du mois, c'est le meilleur match du joueur lui-même. « Face à quel bloc » : bloc haut si le centre de l'équipe adverse est à 45 m ou plus de son but, bas sous 35 m, convention proposée à valider.

## Nature de chaque valeur

| Nature | Sens | Comment l'écrire |
|---|---|---|
| `annotee` | relevée à la main | « 12 passes relevées » |
| `calculee` | calcul exact sur des relevés | « 9 sur 12 » |
| `estimee` | dépend du suivi vidéo | « environ 41 m, estimation vidéo » |
| `modele` | probabilité apprise ailleurs | « 0,12 xG, modèle appris sur des professionnels » |
| `indisponible` | donnée absente | « non mesurable : il manque… » |

Une mesure GPS est la seule appelée « mesurée », avec son appareil.

## Lire sans se tromper
- Regarde `n` avant la valeur, puis `note`.
- xG, xT, xPass comparent des situations. Ils ne jugent pas un joueur.
- « Meilleure solution » veut dire : selon le modèle, à cet instant. Le joueur ne la voyait peut-être pas.
- « Structure lue » décrit la hauteur des joueurs à un instant, pas le système annoncé.
- Le contrôle du terrain ignore l'orientation. Un gardien non suivi fausse les zones devant le but.
- Une pression est une proximité au porteur, pas une intention.

## Score de rôle
Indicateurs et poids sont dans `modeles/roles.json`. Pour changer un rôle ou en créer un : `prive/referentiel/roles.json`, même format. Pas de score sans 10 joueurs de référence comparables ; l'outil donne alors les indicateurs seuls. Pour le couper : `"score": {"actif": false}`. Un rôle probable est une lecture de la place moyenne ; l'entraîneur le corrige dans `match.json`, clé `roles`.
