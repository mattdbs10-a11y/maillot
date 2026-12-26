---
name: analyse-match
description: Analyse complète d'un match à partir de la vidéo, avec l'équipe d'agents. Codage, analyse tactique, contrôle, rapport staff. À utiliser quand l'entraîneur demande d'analyser un match ou une vidéo.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. **Cadrer.** Localise la vidéo (`prive/`, ou Drive). Crée le match avec `pep.py nouveau`. Remplis `fiche.md` avec ce que l'entraîneur a donné ; pose en une fois les questions indispensables : couleurs, sens d'attaque, score, 3 questions prioritaires. Pour notre équipe, demande la feuille de match (numéro, joueur, poste, remplacements avec la minute, maillot porté) si elle n'est pas jointe ; reporte-la dans `effectif`, `postes` et `minutes` de `match.json`. Si le modèle de jeu est absent ou « À VALIDER », continue et signale-le.
2. **Coder.** `pep.py infos`. Choisis avec l'entraîneur 2 ou 3 codes à relever de façon exhaustive (`couverture.csv`) ; le reste est exploratoire. Annonce la couverture prévue : un match entier se code par échantillon ou par phases, pas image par image. Au-delà de 30 minutes, lance 2 à 4 `analyste-video` en parallèle, chacun avec un intervalle et **son propre dossier** (`parts/1/observations.csv`, ids O100+, O200+, ...). Fusionne toi-même observations et couvertures, harmonise les étiquettes `LIBRE`, puis `pep.py verifier --video`.
3. **Valider les faits clés.** Montre à l'entraîneur les 5 à 10 séquences qui porteront l'analyse et les ambiguës. Inscris ses réponses avec `pep.py valider`. S'il ne répond pas, tout reste `hypothese`.
4. **Analyser.** `analyste-donnees` (`donnees.md`) puis `analyste-tactique` (`analyse.md`).
5. **Contrôler.** `controleur`. Corrige ou retire chaque BLOQUANT, puis repasse le contrôle.
6. **Livrer.** `redacteur` en version staff ; version joueurs, playlists et séance si demandées. Envoie les fichiers.
   Vidéo habillée (arrêts sur image, tracés, mini-terrain) : **seulement sur demande de l'entraîneur**, avec `/habillage`. À la remise, dis en une ligne qu'elle n'est pas incluse et qu'il peut la demander.

Dis toujours : minutes réellement examinées, pas d'image, hors champ, nombre de points validés par l'entraîneur.

**Boucle.** Ouvre avec `outils/boucle.py etat` : objectifs en cours et hypothèses à revoir dans ce match. Ferme en inscrivant problèmes et hypothèses retenus. Avec actions et positions codées, propose `/analyse-avancee`.
