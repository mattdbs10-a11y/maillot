---
name: habillage
description: Vidéo habillée en mouvement (suivi de joueurs, lignes reliées, bloc équipe, demi-espaces, phare, trace de course, zoom). À utiliser seulement quand l'entraîneur demande un habillage, des tracés ou une vidéo dessinée.
---
Seulement sur demande de l'entraîneur. Mode d'emploi et réglages : `modeles/habillage.md`.

1. **Choisir.** Une action de 5 à 15 secondes par réglage, une idée par passage, un ou deux effets. Pars d'une observation codée `[O..]` ; sinon, dis que l'idée n'est pas codée. Si la demande tient en une phrase (« de 12:30 à 12:40, bloc adverse et phare sur le 6 »), lance-toi sans poser de question.
2. **Préparer.** `habillage.py preparer VIDEO prive/matchs/<match>/habillage/<action> --debut --fin --ancre`. Ancre : l'instant net où le plus de joueurs et de lignes du terrain sont visibles.
3. **Pointer.** Avec `image --zone`, relève 6 à 12 repères du terrain et les pieds des joueurs utiles. Un numéro ne s'écrit que s'il est lisible ou confirmé.
4. **Suivre, puis regarder `controle.jpg`.** Chaque anneau est-il aux pieds du bon joueur, sur les huit images ? Corrige les pertes par des recalages et relance. L'absence d'alerte ne prouve rien : une couleur proche peut tromper le suivi. Un joueur impossible à suivre n'est pas tracé, et tu le dis.
5. **Aperçu**, puis `rendre --controle-fait`. N'utilise cette option qu'après avoir réellement regardé la planche.
6. **Livrer** avec `SendUserFile`. Dis quels joueurs ont été recalés ou retirés, et que les distances sont approximatives. La mention « non validée » ne change qu'après validation de l'entraîneur sur ces observations.

La vidéo contient des images de joueurs : elle reste dans `prive/`. Dépôt sur Drive avec accord.
