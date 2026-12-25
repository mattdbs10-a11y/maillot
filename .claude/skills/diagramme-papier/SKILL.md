---
name: diagramme-papier
description: Transforme un croquis papier ou une photo de tableau en schéma de terrain propre et modifiable. À utiliser quand l'entraîneur envoie un dessin.
---
1. Ouvre l'image. Relève sens du jeu, limites, joueurs par couleur, ballon, matériel, zones, flèches. Compte-les.
2. Liste les ambiguïtés et demande. N'invente ni symbole ni trajectoire.
3. Écris le JSON selon `modeles/schemas.md` dans `prive/seances/<id>/`, puis `python3 outils/schema.py validate` et `render`.
4. Convertis en PNG avec Chromium si l'entraîneur le lira sur téléphone. Compare avec l'original : nombre, positions, directions.
5. Remets l'image. Numéros ou postes, jamais de noms.
