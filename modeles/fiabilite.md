# Mesurer si l'on peut faire confiance au codage

À faire une fois avant de s'appuyer sur les agents, puis à chaque changement de caméra ou de méthode.

1. Choisis 2 ou 3 extraits de 5 minutes, de lumière et d'angle différents. Fixe à l'avance 3 codes à relever.
2. L'entraîneur code **seul** toutes les opportunités, réalisées ou non, dans un dossier. Il ne regarde pas le codage de l'agent.
3. `analyste-video` code les mêmes extraits dans un autre dossier, sans voir le premier.
4. `python3 outils/pep.py fiabilite DOSSIER_ENTRAINEUR DOSSIER_AGENT`
5. Regarde chaque « inventé » et chaque « manqué » : définition floue, angle, ou erreur de lecture ? Corrige la définition, puis refais le test sur **un extrait nouveau**.

**Précision** : part des séquences de l'agent qui existent vraiment. **Rappel** : part des séquences réelles qu'il a trouvées.

Repères de départ proposés, à ajuster **avant** le test et non pour faire passer un résultat :

| Résultat | Usage |
|---|---|
| Précision ≥ 85 % et rappel ≥ 75 % sur 30 cas ou plus | Comptages utilisables, avec contrôle des séquences clés |
| En dessous, ou moins de 30 cas | L'agent propose des séquences ; aucun comptage dans un rapport |
| Écart médian supérieur à 2 s | Resserrer le pas des planches |

Un code peut être fiable et un autre non : décide code par code. Note le résultat dans `prive/referentiel/fiabilite.md`.
