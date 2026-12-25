# Codage

## observations.csv

Une ligne = une **opportunité** : une situation où le comportement pouvait se produire, qu'il se soit produit ou non. Mets entre guillemets tout texte contenant une virgule.

| Colonne | Contenu |
|---|---|
| id | O1, O2, ... jamais réutilisé |
| debut, fin | temps **vidéo** (mm:ss ou hh:mm:ss), pas la minute de match |
| equipe | `nous`, `adverse` : équipe dont on décrit le comportement |
| joueurs | numéros lisibles ou postes ; vide si incertain |
| phase | `org_off`, `org_def`, `trans_off`, `trans_def`, `cpa_off`, `cpa_def` |
| code | code de `modeles/dictionnaire.csv` (lire critère et contre-exemple avant de coder), sinon `LIBRE` |
| realise | `oui` : le critère est rempli ; `non` : l'opportunité existait mais pas le comportement ; `non_visible` |
| comportement | précision courte ; obligatoire et stable si `LIBRE` |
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

Certains codes décrivent un défaut (DEF_02, DEF_03, DEF_04, TRA_03) : `realise=oui` signifie que le défaut est présent.

## couverture.csv

Colonnes `code,equipe,debut,fin`. Une ligne déclare : « entre ces deux temps, j'ai relevé **toutes** les opportunités de ce code pour cette équipe ». C'est la seule base autorisée pour écrire « 4 contre-pressings sur 9 pertes ». Sans elle, `compter` affiche « non mesurable ». Ne la déclare pas pour un balayage rapide.

## Adapter le dictionnaire

Les 18 codes sont des propositions. `prive/referentiel/dictionnaire.csv`, mêmes colonnes, remplace un code existant ou en ajoute. Toute modification demande l'accord de l'entraîneur. Un changement de définition rend les comptages antérieurs non comparables : crée un nouveau code.
