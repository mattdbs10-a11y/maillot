---
name: adapter-seance
description: Adapte une séance prête à un changement d'effectif, de terrain, de durée ou d'objectif. À utiliser quand il manque des joueurs ou que les conditions changent.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

Urgence possible : si la séance commence bientôt, réponds directement, sans agent, avec les seuls changements.

1. Charge la séance (`python3 outils/seances.py show ID`) et la contrainte nouvelle.
2. Garde l'intention. `coach-adjoint` recalcule groupes, rotations, espaces et temps ; `validate` doit passer.
3. Montre avant / après, bloc par bloc, et ce que l'on perd.
4. L'ancienne version reste dans l'historique. La nouvelle n'est enregistrée qu'avec accord.
