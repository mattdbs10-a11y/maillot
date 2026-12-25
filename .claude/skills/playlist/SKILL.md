---
name: playlist
description: Clips et montage à partir des observations codées. À utiliser pour préparer une séquence vidéo sur un thème, un joueur ou un principe.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Précise thème, public et durée visée. Au-delà de 8 clips pour des joueurs, propose de réduire.
2. Choisis des observations existantes, avec réussites et échecs du même comportement. S'il n'y en a pas, lance `analyste-video`.
3. Propose l'ordre : problème, contre-exemple réussi, question au groupe. L'entraîneur valide.
4. `pep.py playlist DOSSIER VIDEO --nom THEME --ids O7,O3,O12`.
5. Ouvre une planche de chaque clip pour vérifier que l'action y est entière ; ajuste `--marge`. Remets `playlist.md` et le montage. Ne les publie nulle part.
