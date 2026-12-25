# pitch-replay : vue 2D animée

Outil libre (MIT) de Sujar Henry : <https://github.com/Sujar-Henry/pitch-replay>. Installation : `outils/installer-pitch-replay.sh`.

**Utile pour** : rejouer une séquence courte en vue de dessus, montrer largeur, longueur, hauteur de ligne ; explorer des données ouvertes.

**Conditions pour une vidéo à nous** : plan large et continu, caméra principale, lignes du terrain visibles. L'étape `calibrate` demande un écran : elle se fait sur l'ordinateur de l'entraîneur, pas dans une session cloud. Une carte graphique est fortement conseillée.

```
cd externe/pitch-replay
.venv/bin/pitch-replay calibrate CLIP.mp4 -o calibration.json
.venv/bin/pitch-replay extract CLIP.mp4 -o tracking --calibration calibration.json
.venv/bin/pitch-replay render tracking -o vue2d.mp4 --lines --shape
.venv/bin/pitch-replay stats tracking
```

**Limites à écrire dans tout rapport qui s'en sert**
- Mesures limitées aux joueurs à l'écran, sur le clip : jamais un total de match.
- Aucune identité de joueur : les numéros affichés sont des pistes, pas des maillots.
- Possession et passes sont des estimations grossières. Le contrôle de l'espace ignore vitesse et orientation.
- Pas de détection de hors-jeu ni d'événements.
- Vérifier la superposition sur l'image avant d'utiliser un seul chiffre.
