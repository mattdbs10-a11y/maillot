---
name: direct
description: Réponse immédiate à un problème rencontré pendant un match, à partir de la mémoire tactique de l'entraîneur. À utiliser quand l'entraîneur décrit un problème en direct, à la mi-temps ou depuis le banc.
---
L'entraîneur est au bord du terrain : la vitesse prime. Aucun agent, aucune question préalable, aucune analyse longue.

1. Lance `python3 outils/pep.py memoire MOTS` avec le système adverse et le problème (`memoire pressing 343`). Si `prive/memoire/` est absent, lis la dernière version des fiches dans le dossier Drive du projet.
2. Réponds en quatre lignes au plus, lisibles sur un téléphone :
   - **Vérifie** : le point à regarder avant de changer quelque chose.
   - **A** : la réponse principale, avec les postes concernés.
   - **B** : l'autre réponse, si elle existe.
   - **Risque** : ce que A ouvre.
   Termine par le numéro de fiche et un lien vers un document marqué `vu=oui`.
3. Aucune fiche ne correspond : dis « pas dans ta mémoire », puis donne une seule proposition, présentée comme la tienne.
4. Ne cite jamais un document non ouvert comme preuve. Ne présente pas une description du banc comme un fait observé à l'image.

Mi-temps : une seule priorité, une consigne par ligne concernée.

Après le match : propose d'ajouter à la fiche ce qui a été essayé et ce qui s'est passé, avec la date et l'adversaire. L'entraîneur valide le texte avant écriture. C'est ce retour qui transforme des idées en réponses éprouvées pour cette équipe.
