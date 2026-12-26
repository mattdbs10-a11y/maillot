---
name: analyse-gps
description: Contrôle et interprète des données GPS ou de charge en vérifiant que les mesures sont comparables. À utiliser dès qu'un export GPS est fourni.
---
Invoquer cette commande vaut autorisation d'utiliser les agents du projet.

1. Place le fichier dans `prive/`. Convertis-le aux colonnes de `modeles/gps.csv`, sans remplir un seuil, une unité ou une durée inconnus. Remplace les noms par des identifiants.
2. `analyste-donnees` lance `pep.py gps` et écrit le rapport selon `modeles/rapports/gps.md`.
3. Demande à l'entraîneur les seuils manquants (réglage de l'appareil). En attendant, ces lignes restent exclues.
4. Interprète par poste, temps de jeu et scénario. Distingue charge externe et ressenti. Aucune conclusion médicale.
5. `controleur`, puis remise.

Une mesure GPS va dans `physique.csv` du match : elle remplace l'estimation vidéo dans `outils/analytique.py`.
