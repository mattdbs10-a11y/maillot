# Colonnes d'observations.csv

Une ligne = une séquence. Mets entre guillemets tout texte contenant une virgule.

| Colonne | Contenu |
|---|---|
| id | O1, O2, ... jamais réutilisé |
| debut, fin | temps **vidéo** (mm:ss ou hh:mm:ss), pas la minute de match |
| equipe | `nous`, `adverse` : équipe dont on décrit le comportement |
| joueurs | numéros lisibles ou postes ; vide si incertain |
| phase | `org_off`, `org_def`, `trans_off`, `trans_def`, `cpa_off`, `cpa_def` |
| comportement | étiquette courte et stable (« contre-pressing », « sortie 3e homme »). Réutilise les étiquettes existantes, sinon les comptages se dispersent |
| principe | code du modèle de jeu (P1, P2, ...), vide si aucun |
| zone | tiers et couloir, si visible |
| fait | ce que l'image montre, sans verbe d'intention |
| interpretation | hypothèse ; vide si visibilité insuffisante |
| visibilite | `complete`, `partielle`, `insuffisante` |
| decision | `adaptee`, `discutable`, `inadaptee`, `non_jugeable` |
| resultat | `reussi`, `echoue`, `neutre`, `non_visible` |
| statut | `hypothese` par défaut ; `valide` / `rejete` par l'entraîneur seulement |
| valide_par | nom de l'entraîneur qui a validé |

Fait : « À 12:04, le latéral droit et le central droit sont sur la même ligne horizontale, l'ailier adverse est seul derrière eux. »
Pas un fait : « Le latéral a oublié son joueur. »
