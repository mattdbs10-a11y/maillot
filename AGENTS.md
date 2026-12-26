# Agents

Neuf agents, tenus dans `.claude/agents/`. Ce document dit qui fait quoi, qui demande quoi à qui, et où la demande laisse une trace. Les règles générales sont dans `CLAUDE.md`.

## Responsabilités

| Agent | Produit | Ne fait pas |
|---|---|---|
| `analyste-video` | faits datés, actions codées, réponses vidéo aux hypothèses, séquences à montrer | conclure |
| `analyste-donnees` | mesures, effectifs, incertitudes, tendances, anomalies, vues, note PFPI (par l'outil) | expliquer pourquoi une équipe joue ainsi |
| `analyste-tactique` | problèmes, mécanismes, hypothèses concurrentes | ajouter un fait ou un chiffre |
| `analyste-individuel` | un joueur dans ses relations et son rôle | modifier une note PFPI, prédire une carrière |
| `scout-adverse` | adversaire, avec la vue inversée des mêmes mesures | généraliser sur un match |
| `methodologue` | situation ou jeu qui fait émerger la réponse | composer la semaine |
| `coach-adjoint` | séance, semaine, objectif, critère, indicateur de progrès, mémoire | valider à la place de l'entraîneur |
| `controleur` | verdict sur les faits, les calculs et les conclusions | corriger |
| `redacteur` | texte staff, texte joueurs | ajouter une idée ou un chiffre |

## La boucle en quinze étapes

| Étape | Responsable | Trace |
|---|---|---|
| 1. Analyse du match | `analyste-video` | `observations.csv` |
| 2. Extraction des données | `analyste-video`, `analyste-donnees` | `evenements.csv`, `positions.csv` |
| 3. Analyse collective | `analyste-donnees`, `analyste-tactique` | `analytique.json` |
| 4. Analyse individuelle | `analyste-individuel` | `prive/joueurs/<id>/` |
| 5. Problématiques | `analyste-tactique` | `boucle.py probleme` |
| 6. Hypothèses | `analyste-tactique` | `boucle.py hypothese` |
| 7. Vérification vidéo | `analyste-video` | `boucle.py relais` |
| 8. Hiérarchisation | l'entraîneur, sur proposition | priorité du problème |
| 9. Transmission | `analyste-tactique` vers `coach-adjoint` | `boucle.py relais` |
| 10. Conception | `methodologue`, `coach-adjoint` | séance `draft` |
| 11. Mise en place | l'entraîneur | séance `validated` |
| 12. Enregistrement | `coach-adjoint` | séance `completed` |
| 13. Match suivant | `analyste-donnees` | `boucle.py match` |
| 14. Évaluation | `analyste-donnees`, `controleur` | `boucle.py bilan` |
| 15. Ajustement | l'entraîneur, sur proposition | `boucle.py ajuster` |

`python3 outils/boucle.py etat` dit où en est chaque étape.

## Notre équipe, les autres équipes

`redacteur` commence par `fiche.py statut`. Notre équipe : fiches, mémoire longue, bilan mensuel. Autre équipe : rapport isolé, rien en mémoire. L'outil refuse d'enregistrer un match sans `"mon_equipe": true` et sans joueurs reliés.

## Comment les agents se parlent

Un agent ne modifie jamais le fichier d'un autre. Il ouvre un **relais** : une demande adressée, rattachée à un problème ou à une hypothèse, qui reste ouverte jusqu'à la réponse.

```
python3 outils/boucle.py relais --de analyste-tactique --a analyste-video --sur H3 "À la perte, qui est à moins de 5 m du porteur entre 12:00 et 20:00 ?"
python3 outils/boucle.py relais --fermer 4 --reponse "4 pertes vues, 1 joueur à moins de 5 m sur 3" --preuves "O12,O15,O18,O21"
```

- Une demande porte une question à laquelle on peut répondre, et l'intervalle à regarder.
- Une réponse exige des preuves. « Non visible » est une réponse, avec la raison.
- Une hypothèse porte l'explication qui la contredit.
- Seul l'entraîneur statue : `boucle.py statuer` et `boucle.py ajuster` attendent sa parole. Aucun agent ne les lance de lui-même.
- La session principale lit les relais ouverts et lance l'agent destinataire. Les agents ne se lancent pas entre eux.

| De | Vers | Quand |
|---|---|---|
| données | vidéo | valeur étonnante : vraie action, ou défaut de suivi ? |
| données | tactique | écart net, avec effectif et incertitude |
| tactique | vidéo | hypothèse à confirmer ou à démentir |
| tactique | données | mesure manquante, autre découpage du match |
| tactique | coach adjoint | problème classé, preuves, comportement attendu |
| coach adjoint | données | indicateur à suivre, valeur de départ |
| contrôleur | auteur du point | point BLOQUANT |
