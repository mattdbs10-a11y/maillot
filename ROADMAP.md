# Feuille de route

L'ordre suit l'utilité pour l'entraîneur et les données disponibles. État exact de chaque élément : `IMPLEMENTATION_STATUS.md`.

## 1. Éprouver sur un vrai match
- Quinze minutes codées et suivies, les deux équipes avec le ballon.
- Test d'accord entre l'entraîneur et l'agent (`modeles/fiabilite.md`).
- Validation par l'entraîneur des seuils : rayon de pression, duel, course.

**Fini quand** : au moins 10 actions tirées au hasard sont confirmées à l'image et chaque définition utilisée est validée.

## 2. Remplir la boucle
- Trois matchs comparables importés, un problème suivi, une séance réalisée, un objectif évalué.

**Fini quand** : `boucle.py bilan` rend un avis sur trois matchs avant et trois après.

## 3. Programmer ce que nos données permettent
- Accélération et freinage maximaux, profils d'intensité : après contrôle du bruit du suivi.
- Trois vues de coups de pied arrêtés, xT par phase, risque par type d'action et par phase.
- Jeu à dix contre onze, changements de rôle en cours de match.
- Points attendus sur la saison.

## 4. Vérifier les modèles à notre niveau
- Dès 200 tirs codés : calibrer le xG. Dès 3 000 passes : calibrer xPass.
- Ajouter score, phase et passe précédente seulement si l'erreur baisse sur des matchs non vus.

## 5. Apprendre de nos matchs
- Dix matchs : références internes par rôle, circuits récurrents, familles de séquences.
- Dix joueurs à 450 minutes : joueurs proches, percentiles internes.

## 6. Demande d'autres données
- GPS à 10 Hz : puissance métabolique, charge, seuils individuels.
- Tracking complet de nombreux matchs : modèles de séquence, imitation, valeur défensive.
- Ballon suivi à l'image : vitesse de circulation exacte.

Pitch Replay reste un projet indépendant, utilisé sans modification (`modeles/pitch-replay.md`).
