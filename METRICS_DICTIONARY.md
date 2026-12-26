# Dictionnaire des mesures
Fichier produit par `python3 outils/metriques.py documenter` à partir de `modeles/metriques.csv`. Ne pas modifier à la main.

1141 entrées. Recherche : `python3 outils/metriques.py chercher pressing`.

Deux informations séparées : le **statut** dit si l'outil sait produire la mesure ; la **nature**, écrite à côté de chaque valeur, dit comment elle a été obtenue (annotée, calculée, estimée par la vidéo, issue d'un modèle, indisponible). Aucune valeur n'est « mesurée » au sens d'un capteur : nous travaillons sur la vidéo.

## Collectif · structure

**Intérêt** : dire si l'équipe s'étire, se resserre ou se coupe en deux, selon la phase  
**Données** : positions des joueurs (suivi vidéo ou export), au moins 8 joueurs de champ visibles par équipe  
**Valide si** : 5 s au moins, joueurs visibles ; comparer à phase et adversaire comparables  
**Limites** : sans gardien ; caméra suiveuse : les joueurs hors champ manquent et faussent largeur et profondeur  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, scout-adverse, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Largeur de l'équipe**<br>`team_width` | m | Écart entre le joueur de champ le plus à gauche et le plus à droite | max(y) − min(y), moyenne sur le temps | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Profondeur de l'équipe**<br>`team_length` | m | Écart entre le joueur de champ le plus bas et le plus haut | max(x) − min(x), moyenne | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Surface occupée**<br>`surface_area` | m² | Aire de l'enveloppe des joueurs de champ | aire de l'enveloppe convexe, moyenne | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Hauteur du centre de l'équipe**<br>`team_centroid` | m | Distance moyenne des joueurs de champ à leur but | moyenne des x | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Étirement**<br>`stretch_index` | m | Distance moyenne des joueurs au centre de l'équipe | moyenne de /joueur − centre/ | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Distance entre les lignes**<br>`interline_distance` | m | Écart moyen entre lignes voisines | lignes par découpage optimal des hauteurs en 3 ou 4 groupes, puis écart des moyennes | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Distance dans les lignes**<br>`intraline_distance` | m | Écart latéral moyen entre voisins d'une même ligne | moyenne des écarts de y dans chaque ligne | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Hauteur de la dernière ligne**<br>`defensive_line_height` | m | Distance de la dernière ligne à son but | moyenne des x du groupe le plus bas | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Hauteur de la ligne médiane**<br>`midfield_line_height` | m | Distance de la ou des lignes du milieu à leur but | moyenne des x des groupes centraux | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Hauteur de la première ligne**<br>`offensive_line_height` | m | Distance de la ligne la plus haute à son but | moyenne des x du groupe le plus haut | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Structures lues**<br>`formation_detection` | texte | Répartition des joueurs par ligne à chaque instant, structures les plus fréquentes | découpage optimal des hauteurs, netteté supérieure à 0,8 | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Densité**<br>`compactness_index` | joueurs/100 m² | Joueurs de champ rapportés à l'espace occupé | 10 × 100 / surface | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Équilibre latéral**<br>`lateral_balance` | indice | Répartition gauche et droite | (joueurs à droite − joueurs à gauche) / joueurs | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Équilibre vertical**<br>`vertical_balance` | m | Position du centre par rapport à la ligne médiane | x du centre − 52,5 | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Synchronisation des déplacements**<br>`team_synchronisation` | 0 à 1 | Part du mouvement partagée par toute l'équipe | norme de la vitesse moyenne / moyenne des normes, équipe en mouvement | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Largeur avec ballon**<br>`attacking_width` | m | Largeur pendant nos possessions | comme la largeur, filtrée | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Profondeur avec ballon**<br>`attacking_depth` | m | Profondeur pendant nos possessions | comme la profondeur, filtrée | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Largeur sans ballon**<br>`defensive_width` | m | Largeur pendant les possessions adverses | comme la largeur, filtrée | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Profondeur sans ballon**<br>`defensive_depth` | m | Profondeur pendant les possessions adverses | comme la profondeur, filtrée | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Distance entre les lignes sans ballon**<br>`defensive_interline_distance` | m | Écart entre lignes pendant les possessions adverses | comme la distance entre les lignes, filtrée | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Densité sans ballon**<br>`defensive_compactness` | joueurs/100 m² | Densité pendant les possessions adverses | comme la densité, filtrée | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Déplacement des adversaires pendant nos passes**<br>`defender_displacement` | m | Mètres parcourus par un adversaire pendant une passe réussie | moyenne /position à l'arrivée − position au départ/ | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Instabilité de la dernière ligne adverse**<br>`defensive_line_disruption` | m | Variation de hauteur de la dernière ligne adverse pendant nos possessions | écart-type | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | calculé |
| **Structures lues (Team Shape)**<br>`team_shape` | texte | Lu à travers « Structures lues » : Répartition des joueurs par ligne à chaque instant, structures les plus fréquentes | découpage optimal des hauteurs, netteté supérieure à 0,8 | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | couvert : `formation_detection` |
| **Structures lues (Formation Evolution)**<br>`formation_evolution` | texte | Lu à travers « Structures lues » : Répartition des joueurs par ligne à chaque instant, structures les plus fréquentes | découpage optimal des hauteurs, netteté supérieure à 0,8 | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | couvert : `formation_detection` |
| **Équilibre latéral (Team Balance)**<br>`team_balance` | indice | Lu à travers « Équilibre latéral » : Répartition gauche et droite | (joueurs à droite − joueurs à gauche) / joueurs | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | couvert : `lateral_balance` |
| **Surface occupée (Space Occupation)**<br>`space_occupation` | m² | Lu à travers « Surface occupée » : Aire de l'enveloppe des joueurs de champ | aire de l'enveloppe convexe, moyenne | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | couvert : `surface_area` |
| **Synchronisation des déplacements (Collective Running Synchronisation)**<br>`collective_running_synchronisation` | 0 à 1 | Lu à travers « Synchronisation des déplacements » : Part du mouvement partagée par toute l'équipe | norme de la vitesse moyenne / moyenne des normes, équipe en mouvement | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | couvert : `team_synchronisation` |
| **Hauteur de la dernière ligne (Depth Control)**<br>`depth_control` | m | Lu à travers « Hauteur de la dernière ligne » : Distance de la dernière ligne à son but | moyenne des x du groupe le plus bas | tracking | courbes de largeur, profondeur et lignes, rejeu 2D | couvert : `defensive_line_height` |

## Collectif · espace et supériorités

**Intérêt** : voir quels espaces l'équipe contrôle et où elle crée ou subit un surnombre  
**Données** : positions des joueurs (suivi vidéo ou export), au moins 8 joueurs de champ visibles par équipe ; possessions et actions pour le ballon  
**Valide si** : mêmes conditions que la structure ; ballon reconstruit pour les mesures liées au ballon  
**Limites** : contrôle = modèle de temps d'arrivée, pas une observation ; gardiens souvent non suivis ; un surnombre n'est pas un avantage s'il n'est pas utilisé  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Contrôle du terrain**<br>`pitch_control` | % | Part du terrain que l'équipe atteindrait avant l'adversaire | modèle de temps d'arrivée (Spearman), moyenne sur le terrain et le temps | modèle entraîné | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Contrôle des zones dangereuses**<br>`dangerous_space_control` | % | Contrôle pondéré par la menace des zones | somme(contrôle × xT) / somme(xT) | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Domination de l'espace**<br>`territorial_dominance` | % | Part du terrain contrôlée à plus de 50 % | cases au-dessus de 0,5 / cases | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Contrôle avec ballon**<br>`offensive_pitch_control` | % | Contrôle du terrain pendant nos possessions | moyenne filtrée | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Contrôle sans ballon**<br>`defensive_pitch_control` | % | Contrôle du terrain pendant les possessions adverses | moyenne filtrée | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Surface de Voronoï**<br>`voronoi_area` | m² | Zone dont le joueur ou l'équipe est le plus proche | partage du terrain au plus proche joueur | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Terrain contrôlé par le joueur**<br>`individual_pitch_control` | % | Part du terrain contrôlée par lui | moyenne de son contrôle | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Contrôle utile du joueur**<br>`pitch_control_contribution` | % | Part de l'espace menaçant contrôlée par lui | somme(contrôle × xT) / somme(xT) | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Occupation des demi-espaces**<br>`half_space_occupation` | joueurs | Joueurs dans les deux demi-espaces, ballon à nous | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Occupation de la zone 14**<br>`zone_14_occupation` | joueurs | Joueurs devant la surface adverse, dans l'axe | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Occupation de la surface adverse**<br>`box_occupation` | joueurs | Joueurs dans la surface adverse, ballon à nous | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Joueurs dans le dos de la défense**<br>`players_behind_defensive_line` | joueurs | Joueurs au-delà du dernier joueur de champ adverse | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Occupation du côté opposé**<br>`weak_side_occupation` | joueurs | Joueurs à plus de 27 m du ballon en largeur | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Surcharge côté ballon**<br>`strong_side_overload` | joueurs | Nous moins eux dans la moitié du terrain côté ballon | moyenne de la différence | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Joueurs devant le ballon**<br>`players_ahead_of_ball` | joueurs | Partenaires plus hauts que le ballon, ballon à nous | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Joueurs derrière le ballon**<br>`players_behind_ball` | joueurs | Joueurs plus bas que le ballon, ballon à l'adversaire | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Supériorité numérique autour du ballon**<br>`numerical_superiority` | % | Temps passé à plus nombreux à moins de 12 m du ballon, ballon à nous | part des instants où nous − eux > 0 | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Infériorité numérique autour du ballon**<br>`numerical_inferiority` | % | Temps passé à moins nombreux à moins de 12 m du ballon, ballon à nous | part des instants où nous − eux < 0 | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Supériorité défensive autour du ballon**<br>`defensive_numerical_superiority` | % | Même mesure, ballon à l'adversaire | part des instants où nous − eux > 0 | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Infériorité défensive autour du ballon**<br>`defensive_numerical_inferiority` | % | Même mesure, ballon à l'adversaire | part des instants où nous − eux < 0 | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Joueurs en équilibre préventif**<br>`rest_defence` | joueurs | Joueurs derrière le ballon quand il est dans le camp adverse | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Supériorité préventive**<br>`rest_defence_structure` | joueurs | Nos joueurs moins les adversaires derrière la ligne du ballon, ballon dans le camp adverse | moyenne de la différence | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Joueurs laissés devant**<br>`rest_attack` | joueurs | Joueurs restés devant le ballon quand l'adversaire l'a | moyenne du comptage | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Protection de l'axe**<br>`protection_of_central_corridor` | joueurs | Joueurs dans l'axe entre le ballon et notre but | moyenne, ballon à moins de 63 m de notre but | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Protection des demi-espaces**<br>`protection_of_half_spaces` | joueurs | Joueurs dans les demi-espaces entre le ballon et notre but | moyenne | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Protection de la surface**<br>`protection_of_penalty_area` | joueurs | Joueurs dans notre surface, ballon à l'adversaire | moyenne | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Protection devant la surface**<br>`protection_of_zone_14` | joueurs | Joueurs dans la zone 14 devant notre surface | moyenne | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Exposition défensive**<br>`defensive_exposure` | % | Temps où l'adversaire a autant ou plus de joueurs que nous entre le ballon et notre but | part des instants | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Couverture défensive**<br>`defensive_coverage` | % | Contrôle de notre zone dangereuse, ballon à l'adversaire | somme(contrôle × xT adverse) / somme(xT) | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Vulnérabilité spatiale**<br>`defensive_vulnerability` | % | Part de notre zone dangereuse contrôlée par l'adversaire | 100 − couverture défensive | tracking | contrôle du terrain, Voronoï, supériorité par zone | calculé |
| **Domination de l'espace (Territory Control)**<br>`territory_control` | % | Lu à travers « Domination de l'espace » : Part du terrain contrôlée à plus de 50 % | cases au-dessus de 0,5 / cases | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `territorial_dominance` |
| **Contrôle du terrain (Spatial Superiority)**<br>`spatial_superiority` | % | Lu à travers « Contrôle du terrain » : Part du terrain que l'équipe atteindrait avant l'adversaire | modèle de temps d'arrivée (Spearman), moyenne sur le terrain et le temps | modèle entraîné | contrôle du terrain, Voronoï, supériorité par zone | couvert : `pitch_control` |
| **Contrôle sans ballon (Space Denial)**<br>`space_denial` | % | Lu à travers « Contrôle sans ballon » : Contrôle du terrain pendant les possessions adverses | moyenne filtrée | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `defensive_pitch_control` |
| **Surcharge côté ballon (Overload Patterns)**<br>`overload_patterns` | joueurs | Lu à travers « Surcharge côté ballon » : Nous moins eux dans la moitié du terrain côté ballon | moyenne de la différence | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `strong_side_overload` |
| **Supériorité numérique autour du ballon (Offensive Numerical Superiority)**<br>`offensive_numerical_superiority` | % | Lu à travers « Supériorité numérique autour du ballon » : Temps passé à plus nombreux à moins de 12 m du ballon, ballon à nous | part des instants où nous − eux > 0 | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `numerical_superiority` |
| **Terrain contrôlé par le joueur (Defensive Space Control)**<br>`defensive_space_control` | % | Lu à travers « Terrain contrôlé par le joueur » : Part du terrain contrôlée par lui | moyenne de son contrôle | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `individual_pitch_control` |
| **Terrain contrôlé par le joueur (Defensive Space Denial)**<br>`defensive_space_denial` | % | Lu à travers « Terrain contrôlé par le joueur » : Part du terrain contrôlée par lui | moyenne de son contrôle | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `individual_pitch_control` |
| **Contrôle du terrain (Team Pitch Control)**<br>`team_pitch_control` | % | Lu à travers « Contrôle du terrain » : Part du terrain que l'équipe atteindrait avant l'adversaire | modèle de temps d'arrivée (Spearman), moyenne sur le terrain et le temps | modèle entraîné | contrôle du terrain, Voronoï, supériorité par zone | couvert : `pitch_control` |
| **Surface de Voronoï (Surface individuelle)**<br>`surface_individuelle` | m² | Lu à travers « Surface de Voronoï » : Zone dont le joueur ou l'équipe est le plus proche | partage du terrain au plus proche joueur | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `voronoi_area` |
| **Surface de Voronoï (Surface collective)**<br>`surface_collective` | m² | Lu à travers « Surface de Voronoï » : Zone dont le joueur ou l'équipe est le plus proche | partage du terrain au plus proche joueur | tracking | contrôle du terrain, Voronoï, supériorité par zone | couvert : `voronoi_area` |

**Intérêt** : voir quels espaces l'équipe contrôle et où elle crée ou subit un surnombre  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : mêmes conditions que la structure ; ballon reconstruit pour les mesures liées au ballon  
**Limites** : contrôle = modèle de temps d'arrivée, pas une observation ; gardiens souvent non suivis ; un surnombre n'est pas un avantage s'il n'est pas utilisé  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Supériorité positionnelle**<br>`positional_superiority` | nombre | Joueur libre placé entre ou derrière des lignes et trouvé par la passe | comptage à la main | annotation vidéo | contrôle du terrain, Voronoï, supériorité par zone | annotation |
| **Supériorité qualitative**<br>`qualitative_superiority` | nombre | Un contre un recherché avec un joueur plus fort que son adversaire direct ; demande de connaître les joueurs | comptage à la main | annotation vidéo | contrôle du terrain, Voronoï, supériorité par zone | annotation |
| **Supériorité dynamique**<br>`dynamic_superiority` | nombre | Joueur lancé contre un adversaire arrêté | comptage à la main | annotation vidéo | contrôle du terrain, Voronoï, supériorité par zone | annotation |
| **Espace utilisé**<br>`space_exploitation` | nombre | Espace libre vu puis attaqué par la passe ou la conduite | comptage à la main | annotation vidéo | contrôle du terrain, Voronoï, supériorité par zone | annotation |

## Collectif · possession

**Intérêt** : savoir ce que l'équipe fait de sa possession, pas seulement combien elle en a  
**Données** : possessions codées et actions codées avec lieu (evenements.csv)  
**Valide si** : intervalles codés en entier (evenements_couverts)  
**Limites** : la possession ne dit pas la domination ; quelques possessions ne font pas une habitude  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, scout-adverse, redacteur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Possession**<br>`possession_percentage` | % | Part du temps de ballon tenu | temps tenu / temps tenu par les deux équipes | données événementielles | frise des possessions, flux entre zones | calculé |
| **Temps de possession**<br>`effective_possession_time` | s | Temps de ballon tenu | somme des possessions codées | données événementielles | frise des possessions, flux entre zones | calculé |
| **Possessions**<br>`possession_count` | nombre | Nombre de possessions | comptage | données événementielles | frise des possessions, flux entre zones | calculé |
| **Durée moyenne d'une possession**<br>`average_possession_duration` | s | Durée moyenne | temps tenu / possessions | données événementielles | frise des possessions, flux entre zones | calculé |
| **Plus longue possession**<br>`possession_duration` | s | Durée maximale | maximum | données événementielles | frise des possessions, flux entre zones | calculé |
| **Passes par possession**<br>`passes_per_possession` | passes | Passes tentées par possession | passes / possessions | données événementielles | frise des possessions, flux entre zones | calculé |
| **Longueur des séquences**<br>`sequence_length` | m | Distance parcourue par le ballon par possession | somme des longueurs d'actions | données événementielles | frise des possessions, flux entre zones | calculé |
| **Vitesse vers le but**<br>`direct_speed` | m/s | Mètres gagnés vers le but par seconde de possession | (x final − x initial) / durée | données événementielles | frise des possessions, flux entre zones | calculé |
| **Zones de départ des possessions**<br>`possession_starting_zone` | texte | Où commencent les possessions | zone de la première action | données événementielles | frise des possessions, flux entre zones | calculé |
| **Zones de fin des possessions**<br>`possession_ending_zone` | texte | Où finissent les possessions | zone de la dernière action | données événementielles | frise des possessions, flux entre zones | calculé |
| **Conservation après récupération**<br>`possession_retention_rate` | % | Possessions tenues 5 s ou plus | possessions ≥ 5 s / possessions observables | données événementielles | frise des possessions, flux entre zones | calculé |
| **Possessions perdues sans tir**<br>`possession_loss_rate` | % | Possessions qui passent à l'adversaire sans tir | pertes / possessions terminées | données événementielles | frise des possessions, flux entre zones | calculé |
| **Field tilt**<br>`field_tilt` | % | Part des actions jouées dans le dernier tiers | nos actions dans leur dernier tiers / celles des deux équipes | données événementielles | frise des possessions, flux entre zones | calculé |
| **Construction réussie**<br>`build_up_success_rate` | % | Possessions parties du premier tiers qui dépassent le milieu | réussies / parties du premier tiers | données événementielles | frise des possessions, flux entre zones | calculé |
| **Construction échouée**<br>`build_up_failure_rate` | % | Possessions parties du premier tiers qui ne dépassent pas le milieu | 100 − réussies | données événementielles | frise des possessions, flux entre zones | calculé |
| **Circuits répétés**<br>`recurrent_passing_sequences` | texte | Suites de trois joueurs revues au moins deux fois | comptage des enchaînements A, B, C en moins de 10 s | données événementielles | frise des possessions, flux entre zones | calculé |
| **Relations les plus fréquentes**<br>`preferred_passing_routes` | texte | Passeur et receveur les plus fréquents | comptage | données événementielles | frise des possessions, flux entre zones | calculé |
| **Troisième homme possible**<br>`third_man_combinations` | nombre | Passe vers l'avant, puis remise en 2 s au plus vers un troisième joueur | règle géométrique sur deux passes | données événementielles | frise des possessions, flux entre zones | calculé |
| **Valeur par possession**<br>`possession_value` | buts | Menace gagnée moins danger des pertes, par possession | moyenne des valeurs d'action | données événementielles | frise des possessions, flux entre zones | calculé |
| **xT par phase**<br>`xt_by_phase_of_play` | buts | xT en construction, attaque placée, transition | à programmer | données événementielles | frise des possessions, flux entre zones | à développer |
| **Passes par possession (Passes per Sequence)**<br>`passes_per_sequence` | passes | Lu à travers « Passes par possession » : Passes tentées par possession | passes / possessions | données événementielles | frise des possessions, flux entre zones | couvert : `passes_per_possession` |
| **Durée moyenne d'une possession (Sequence Duration)**<br>`sequence_duration` | s | Lu à travers « Durée moyenne d'une possession » : Durée moyenne | temps tenu / possessions | données événementielles | frise des possessions, flux entre zones | couvert : `average_possession_duration` |
| **Valeur par possession (Expected Possession Value)**<br>`expected_possession_value` | buts | Lu à travers « Valeur par possession » : Menace gagnée moins danger des pertes, par possession | moyenne des valeurs d'action | données événementielles | frise des possessions, flux entre zones | couvert : `possession_value` |
| **Troisième homme possible (Third-Man Patterns)**<br>`third_man_patterns` | nombre | Lu à travers « Troisième homme possible » : Passe vers l'avant, puis remise en 2 s au plus vers un troisième joueur | règle géométrique sur deux passes | données événementielles | frise des possessions, flux entre zones | couvert : `third_man_combinations` |
| **Circuits répétés (Build-Up Patterns)**<br>`build_up_patterns` | texte | Lu à travers « Circuits répétés » : Suites de trois joueurs revues au moins deux fois | comptage des enchaînements A, B, C en moins de 10 s | données événementielles | frise des possessions, flux entre zones | couvert : `recurrent_passing_sequences` |
| **Circuits répétés (Pattern Frequency)**<br>`pattern_frequency` | texte | Lu à travers « Circuits répétés » : Suites de trois joueurs revues au moins deux fois | comptage des enchaînements A, B, C en moins de 10 s | données événementielles | frise des possessions, flux entre zones | couvert : `recurrent_passing_sequences` |
| **Relations les plus fréquentes (Les circuits de conservation)**<br>`les_circuits_de_conservation` | texte | Lu à travers « Relations les plus fréquentes » : Passeur et receveur les plus fréquents | comptage | données événementielles | frise des possessions, flux entre zones | couvert : `preferred_passing_routes` |

## Collectif · progression

**Intérêt** : voir par où et comment l'équipe avance  
**Données** : actions codées avec lieu (evenements.csv) ; positions adverses pour les lignes cassées et le packing  
**Valide si** : passes réussies avec départ et arrivée localisés  
**Limites** : une passe progressive n'est pas toujours le bon choix ; lignes et packing dépendent de la visibilité du bloc  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Passes progressives**<br>`progressive_passes` | nombre | Passe réussie qui rapproche nettement du but | gain vers le but de 30 m (camp propre), 15 m (à cheval) ou 10 m (camp adverse), définition Wyscout | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Distance progressive**<br>`progressive_distance` | m | Mètres gagnés vers le but par les passes réussies | somme des gains positifs | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Verticalité**<br>`verticality_index` | indice | Part de la distance de passe qui va vers le but | somme(gain en x) / somme(longueurs) | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Passes vers l'avant**<br>`forward_passes` | nombre | Passes qui avancent de plus de 2 m | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Passes vers l'arrière**<br>`backward_passes` | nombre | Passes qui reculent de plus de 2 m | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Passes latérales**<br>`lateral_passes` | nombre | Passes entre −2 et +2 m | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Part de passes vers l'avant**<br>`forward_pass_ratio` | % | Passes vers l'avant sur passes localisées | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Renversements**<br>`switches_of_play` | nombre | Passe réussie qui traverse au moins la moitié de la largeur | /y2 − y1/ ≥ 34 m | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Passes reçues près du but**<br>`deep_completions` | nombre | Passe réussie reçue à 20 m du but au plus, hors centres | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Entrées dans le dernier tiers**<br>`final_third_entries` | nombre | Passe réussie qui franchit la ligne des 70 m | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Entrées dans la surface**<br>`box_entries` | nombre | Passe réussie de l'extérieur vers l'intérieur de la surface | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Entrées en zone 14**<br>`zone_14_entries` | nombre | Passe réussie vers la zone 14 | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Entrées dans les demi-espaces hauts**<br>`half_space_entries` | nombre | Passe réussie vers un demi-espace du dernier tiers | comptage | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Progression à gauche**<br>`left_side_progression` | % | Part des passes progressives qui arrivent à gauche | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Progression à droite**<br>`right_side_progression` | % | Part des passes progressives qui arrivent à droite | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Progression dans l'axe**<br>`central_progression` | % | Part des passes progressives qui arrivent dans l'axe | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Progression par les ailes**<br>`wide_progression` | % | Part des passes progressives qui arrivent sur une aile | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Progression par les demi-espaces**<br>`half_space_progression` | % | Part des passes progressives qui arrivent dans un demi-espace | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Passes qui cassent une ligne**<br>`line_breaking_passes` | nombre | Passe réussie qui traverse une ligne adverse | croisement avec une ligne d'au moins deux joueurs, ou qualificatif « lignes » | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Lignes dépassées**<br>`defensive_lines_bypassed` | nombre | Total des lignes traversées | somme | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Adversaires éliminés**<br>`opponents_bypassed` | nombre | Adversaires qui passent derrière la ligne du ballon | adversaires plus hauts que le départ et plus bas que l'arrivée | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Packing moyen**<br>`packing_rate` | adversaires/passe | Adversaires éliminés par passe réussie | éliminés / passes | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Menace créée par la passe (xT)**<br>`xt_added` | buts | Hausse de la probabilité de marquer selon la zone | xT arrivée − xT départ, passes réussies | modèle entraîné | passes progressives, passes qui cassent une ligne, xT | calculé |
| **xT par possession**<br>`xt_per_possession` | buts | Menace créée par possession | xT / possessions | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Conduites progressives**<br>`progressive_carries` | nombre | Conduite qui rapproche nettement du but | mêmes seuils que les passes progressives | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Distance en conduite**<br>`carry_distance` | m | Mètres parcourus ballon au pied | somme départ-arrivée des conduites de 5 m et plus | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Vitesse de conduite**<br>`carry_speed` | km/h | Vitesse moyenne des conduites | distance / durée | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Conduites qui cassent une ligne**<br>`line_breaking_carries` | nombre | Conduite qui traverse une ligne adverse | même règle que la passe | données événementielles | passes progressives, passes qui cassent une ligne, xT | calculé |
| **Menace créée en conduite**<br>`carry_xt` | buts | Hausse d'xT pendant la conduite | xT arrivée − xT départ | modèle entraîné | passes progressives, passes qui cassent une ligne, xT | calculé |
| **xT par possession (xT per Sequence)**<br>`xt_per_sequence` | buts | Lu à travers « xT par possession » : Menace créée par possession | xT / possessions | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_per_possession` |
| **Renversements (Switch-of-Play Patterns)**<br>`switch_of_play_patterns` | nombre | Lu à travers « Renversements » : Passe réussie qui traverse au moins la moitié de la largeur | /y2 − y1/ ≥ 34 m | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `switches_of_play` |
| **Packing moyen (Packing)**<br>`packing` | adversaires/passe | Lu à travers « Packing moyen » : Adversaires éliminés par passe réussie | éliminés / passes | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `packing_rate` |
| **Menace créée par la passe (xT) (Player xT)**<br>`player_xt` | buts | Lu à travers « Menace créée par la passe (xT) » : Hausse de la probabilité de marquer selon la zone | xT arrivée − xT départ, passes réussies | modèle entraîné | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_added` |
| **Menace créée par la passe (xT) (Team xT)**<br>`team_xt` | buts | Lu à travers « Menace créée par la passe (xT) » : Hausse de la probabilité de marquer selon la zone | xT arrivée − xT départ, passes réussies | modèle entraîné | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_added` |
| **xT par possession (xT by Possession)**<br>`xt_by_possession` | buts | Lu à travers « xT par possession » : Menace créée par possession | xT / possessions | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_per_possession` |
| **xT par possession (xT by Sequence)**<br>`xt_by_sequence` | buts | Lu à travers « xT par possession » : Menace créée par possession | xT / possessions | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_per_possession` |
| **xT par possession (Pattern xT)**<br>`pattern_xt` | buts | Lu à travers « xT par possession » : Menace créée par possession | xT / possessions | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_per_possession` |
| **Menace créée par la passe (xT) (xT généré)**<br>`xt_genere` | buts | Lu à travers « Menace créée par la passe (xT) » : Hausse de la probabilité de marquer selon la zone | xT arrivée − xT départ, passes réussies | modèle entraîné | passes progressives, passes qui cassent une ligne, xT | couvert : `xt_added` |
| **Passes progressives (Passes progressives)**<br>`passes_progressives` | nombre | Lu à travers « Passes progressives » : Passe réussie qui rapproche nettement du but | gain vers le but de 30 m (camp propre), 15 m (à cheval) ou 10 m (camp adverse), définition Wyscout | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `progressive_passes` |
| **Passes qui cassent une ligne (Passes cassant les lignes)**<br>`passes_cassant_les_lignes` | nombre | Lu à travers « Passes qui cassent une ligne » : Passe réussie qui traverse une ligne adverse | croisement avec une ligne d'au moins deux joueurs, ou qualificatif « lignes » | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `line_breaking_passes` |
| **Progression à gauche (Les déséquilibres entre les côtés du terrain)**<br>`les_desequilibres_entre_les_cotes_du_terrain` | % | Lu à travers « Progression à gauche » : Part des passes progressives qui arrivent à gauche | rapport | données événementielles | passes progressives, passes qui cassent une ligne, xT | couvert : `left_side_progression` |

## Collectif · création et finition

**Intérêt** : séparer la qualité des occasions de la réussite du jour  
**Données** : actions codées avec lieu (evenements.csv) ; qualificatifs pour les cas particuliers  
**Valide si** : tirs localisés ; un match donne très peu de tirs  
**Limites** : xG appris sur des adultes professionnels, non vérifié à notre niveau ; un écart sur un match relève souvent du hasard  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Tirs**<br>`total_shots` | nombre | Tirs codés | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Tirs cadrés**<br>`shots_on_target` | nombre | Tirs cadrés, buts compris | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Tirs non cadrés**<br>`shots_off_target` | nombre | Tirs à côté ou au-dessus | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Tirs contrés**<br>`blocked_shots` | nombre | Tirs arrêtés par un joueur de champ | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Buts**<br>`goals` | nombre | Buts marqués | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **xG**<br>`expected_goals_xg` | buts | Buts attendus selon la qualité des tirs | somme des probabilités du modèle xG | modèle entraîné | carte des tirs, xG cumulé | calculé |
| **xG hors penalty**<br>`non_penalty_xg` | buts | xG sans les penaltys | somme | modèle entraîné | carte des tirs, xG cumulé | calculé |
| **xG par tir**<br>`xg_per_shot` | buts | Qualité moyenne d'un tir | xG / tirs | données événementielles | carte des tirs, xG cumulé | calculé |
| **xG par possession**<br>`xg_per_possession` | buts | xG rapporté aux possessions | xG / possessions | données événementielles | carte des tirs, xG cumulé | calculé |
| **xG par attaque**<br>`xg_per_attack` | buts | xG rapporté aux possessions entrées dans le dernier tiers | xG / attaques | données événementielles | carte des tirs, xG cumulé | calculé |
| **Buts moins xG**<br>`goals_minus_xg` | buts | Écart entre buts et xG | différence, avec la marge due au hasard | données événementielles | carte des tirs, xG cumulé | calculé |
| **Distance des tirs**<br>`shot_distance` | m | Distance moyenne au centre du but | moyenne | données événementielles | carte des tirs, xG cumulé | calculé |
| **Ouverture du but au tir**<br>`shot_angle` | ° | Angle sous lequel le tireur voit le but | angle entre les poteaux, moyenne | données événementielles | carte des tirs, xG cumulé | calculé |
| **xG après tir**<br>`post_shot_xg` | buts | Probabilité de but selon l'endroit visé du cadre | modèle appris sur les tirs cadrés, demande cadre_y et cadre_z | modèle entraîné | carte des tirs, xG cumulé | calculé |
| **Pression au tir**<br>`defensive_pressure_at_shot` | m | Distance du défenseur le plus proche au moment du tir | moyenne | données événementielles | carte des tirs, xG cumulé | calculé |
| **Conversion**<br>`shot_conversion_rate` | % | Buts sur tirs | rapport | données événementielles | carte des tirs, xG cumulé | calculé |
| **Grosses occasions**<br>`big_chances` | nombre | Tirs marqués « grosse occasion » | comptage du qualificatif | données événementielles | carte des tirs, xG cumulé | calculé |
| **Grosses occasions manquées**<br>`big_chances_missed` | nombre | Grosses occasions sans but | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Centres**<br>`crosses` | nombre | Centres tentés | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Centres réussis**<br>`successful_crosses` | nombre | Centres reçus par un partenaire | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Dernières passes avant un tir**<br>`key_passes` | nombre | Passe reçue par le tireur dans les 10 s avant son tir | enchaînement passe-tir | données événementielles | carte des tirs, xG cumulé | calculé |
| **Passes décisives**<br>`assists` | nombre | Dernière passe avant un but | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Avant-dernières passes décisives**<br>`pre_assists` | nombre | Passe qui précède la passe décisive | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **xA**<br>`expected_assists_xa` | buts | Valeur des tirs créés par la passe | somme des xG des tirs qui suivent (« xG assisté ») | données événementielles | carte des tirs, xG cumulé | calculé |
| **Actions menant à un tir**<br>`shot_creating_actions` | nombre | Les deux dernières actions avant chaque tir | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Actions menant à un but**<br>`goal_creating_actions` | nombre | Les deux dernières actions avant chaque but | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **xG des possessions où il participe**<br>`xg_chain` | buts | xG de toutes les possessions où il touche le ballon | somme | données événementielles | carte des tirs, xG cumulé | calculé |
| **xG de construction**<br>`xg_buildup` | buts | Même somme sans le tireur ni le passeur | somme | données événementielles | carte des tirs, xG cumulé | calculé |
| **Passes en profondeur**<br>`through_balls` | nombre | Passes dans le dos de la défense | qualificatif « profondeur » | données événementielles | carte des tirs, xG cumulé | calculé |
| **Centres en retrait**<br>`cutbacks` | nombre | Ballons en retrait depuis la ligne de but | qualificatif « retrait » | données événementielles | carte des tirs, xG cumulé | calculé |
| **Points attendus**<br>`match_xpts` | points | Points qu'une telle somme d'occasions donne en moyenne | loi exacte du nombre de buts des deux équipes à partir des xG de chaque tir | données événementielles | carte des tirs, xG cumulé | calculé |
| **Buts hors penalty**<br>`non_penalty_goals` | nombre | Buts sans les penaltys | comptage | données événementielles | carte des tirs, xG cumulé | calculé |
| **Buts moins xG (Finishing Efficiency)**<br>`finishing_efficiency` | buts | Lu à travers « Buts moins xG » : Écart entre buts et xG | différence, avec la marge due au hasard | données événementielles | carte des tirs, xG cumulé | couvert : `goals_minus_xg` |
| **xG par tir (Shot Quality)**<br>`shot_quality` | buts | Lu à travers « xG par tir » : Qualité moyenne d'un tir | xG / tirs | données événementielles | carte des tirs, xG cumulé | couvert : `xg_per_shot` |
| **Grosses occasions (Big Chances Created)**<br>`big_chances_created` | nombre | Lu à travers « Grosses occasions » : Tirs marqués « grosse occasion » | comptage du qualificatif | données événementielles | carte des tirs, xG cumulé | couvert : `big_chances` |
| **Actions menant à un tir (Chance Creation)**<br>`chance_creation` | nombre | Lu à travers « Actions menant à un tir » : Les deux dernières actions avant chaque tir | comptage | données événementielles | carte des tirs, xG cumulé | couvert : `shot_creating_actions` |
| **xG (Expected Goals)**<br>`expected_goals` | buts | Lu à travers « xG » : Buts attendus selon la qualité des tirs | somme des probabilités du modèle xG | modèle entraîné | carte des tirs, xG cumulé | couvert : `expected_goals_xg` |
| **xA (Expected Assists)**<br>`expected_assists` | buts | Lu à travers « xA » : Valeur des tirs créés par la passe | somme des xG des tirs qui suivent (« xG assisté ») | données événementielles | carte des tirs, xG cumulé | couvert : `expected_assists_xa` |
| **Buts moins xG (xG Overperformance)**<br>`xg_overperformance` | buts | Lu à travers « Buts moins xG » : Écart entre buts et xG | différence, avec la marge due au hasard | données événementielles | carte des tirs, xG cumulé | couvert : `goals_minus_xg` |
| **Conversion (Shot Conversion)**<br>`shot_conversion` | % | Lu à travers « Conversion » : Buts sur tirs | rapport | données événementielles | carte des tirs, xG cumulé | couvert : `shot_conversion_rate` |
| **xG de construction (Build-Up Contribution)**<br>`build_up_contribution` | buts | Lu à travers « xG de construction » : Même somme sans le tireur ni le passeur | somme | données événementielles | carte des tirs, xG cumulé | couvert : `xg_buildup` |
| **xA (xA)**<br>`xa` | buts | Lu à travers « xA » : Valeur des tirs créés par la passe | somme des xG des tirs qui suivent (« xG assisté ») | données événementielles | carte des tirs, xG cumulé | couvert : `expected_assists_xa` |
| **xG (xG)**<br>`xg` | buts | Lu à travers « xG » : Buts attendus selon la qualité des tirs | somme des probabilités du modèle xG | modèle entraîné | carte des tirs, xG cumulé | couvert : `expected_goals_xg` |
| **xA (xG Assisted basé sur la valeur du tir créé par une passe)**<br>`xg_assisted_base_sur_la_valeur_du_tir_cree_par_une_passe` | buts | Lu à travers « xA » : Valeur des tirs créés par la passe | somme des xG des tirs qui suivent (« xG assisté ») | données événementielles | carte des tirs, xG cumulé | couvert : `expected_assists_xa` |

**Intérêt** : séparer la qualité des occasions de la réussite du jour  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : tirs localisés ; un match donne très peu de tirs  
**Limites** : xG appris sur des adultes professionnels, non vérifié à notre niveau ; un écart sur un match relève souvent du hasard  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Surcharger pour isoler**<br>`overload_to_isolate` | nombre | Attirer d'un côté puis trouver un un contre un à l'opposé | comptage à la main | annotation vidéo | carte des tirs, xG cumulé | annotation |
| **Position du gardien au tir**<br>`goalkeeper_position_at_shot` | texte | À relever si le gardien n'est pas suivi ; suivi, il entre directement dans l'xG | comptage à la main | annotation vidéo | carte des tirs, xG cumulé | annotation |

**Intérêt** : séparer la qualité des occasions de la réussite du jour  
**Données** : apprendre un modèle passe-but ; la version « xG assisté » est calculée  
**Valide si** : tirs localisés ; un match donne très peu de tirs  
**Limites** : xG appris sur des adultes professionnels, non vérifié à notre niveau ; un écart sur un match relève souvent du hasard  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **xA de passe**<br>`xa_base_sur_la_probabilite_qu_une_passe_devienne_decisive` | buts | Probabilité qu'une passe donne un but, tir ou non | apprentissage à faire | modèle entraîné | carte des tirs, xG cumulé | modèle à entraîner |

## Collectif · pressing

**Intérêt** : savoir si l'on presse au bon moment, ensemble, et ce que cela rapporte  
**Données** : positions des joueurs (suivi vidéo ou export), au moins 8 joueurs de champ visibles par équipe, porteur reconstruit à partir des actions  
**Valide si** : porteur adverse suivi au moins 5 s ; 10 pressions pour un pourcentage  
**Limites** : être à 3 m n'est pas toujours presser ; la récupération qui suit n'est pas forcément due à la pression  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Pressions**<br>`pressures` | nombre | Joueur à 3 m au plus du porteur adverse pendant 0,3 s | détection sur les positions | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Pressions suivies d'une récupération**<br>`successful_pressures` | nombre | Pression suivie d'une récupération de l'équipe dans les 5 s | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Réussite du pressing**<br>`pressing_success_rate` | % | Part des pressions suivies d'une récupération | rapport | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Fréquence de pression**<br>`pressing_frequency` | par min | Pressions par minute de porteur adverse suivi | rapport | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Hauteur des pressions**<br>`pressing_height` | m | Distance moyenne des pressions à notre but | moyenne | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Durée des pressions**<br>`pressing_duration` | s | Durée moyenne d'une pression | moyenne | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Vitesse d'approche**<br>`pressing_speed` | km/h | Vitesse dans la seconde avant la pression | moyenne | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Angle de pression**<br>`pressing_angle` | ° | Angle entre le presseur, le porteur et le but visé | 0° en face, 180° dans le dos | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Délai du second presseur**<br>`pressing_synchronisation` | s | Temps entre la première et la deuxième pression sur le même porteur | moyenne | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Situations qui précèdent la pression**<br>`pressing_triggers` | texte | Type de passe reçue dans les 3 s avant | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Pressions franchies**<br>`pressing_bypassed` | nombre | Passes adverses réussies vers l'avant sous pression | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Pressions à plusieurs**<br>`collective_pressures` | nombre | Pressions où un partenaire presse le même porteur en même temps | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Délai de pression**<br>`time_to_pressure` | s | Temps entre la réception adverse et la première pression | moyenne des réceptions pressées | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Distance au porteur**<br>`distance_to_ball_carrier` | m | Distance du joueur le plus proche du porteur adverse | moyenne | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Temps de porteur sous pression**<br>`pressure_on_ball_carrier` | % | Part du temps de port avec un joueur à 3 m au plus | rapport | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Passes en arrière sous pression**<br>`forced_backward_passes` | nombre | Passes adverses vers l'arrière pendant la pression | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Passes ratées sous pression**<br>`forced_errors` | nombre | Passes adverses ratées pendant la pression | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Sorties de pression**<br>`press_escape_rate` | % | Pressions subies sans perte dans les 5 s | rapport | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Résistance adverse au pressing**<br>`press_resistance_allowed` | % | Pressions sans récupération dans les 5 s | rapport | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Lignes de passe fermées**<br>`passing_lane_denial` | % | Lignes de passe adverses coupées par un joueur | part des lignes ballon-partenaire (35 m au plus) à moins de 1,5 m d'un défenseur | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Contre-pressions**<br>`counterpressures` | nombre | Pressions dans les 5 s après la perte | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Contre-pressions réussies**<br>`successful_counterpressures` | nombre | Contre-pressions suivies d'une récupération en 5 s | comptage | tracking | carte et chaleur des pressions, PPDA | calculé |
| **PPDA**<br>`ppda` | passes/action | Passes adverses laissées par action défensive | passes adverses dans leurs 60 % / tacles, interceptions, fautes et duels dans la même zone | tracking | carte et chaleur des pressions, PPDA | calculé |
| **PPDA adverse**<br>`oppda` | passes/action | PPDA de l'adversaire contre nous | même calcul inversé | tracking | carte et chaleur des pressions, PPDA | calculé |
| **Sorties de pression (Press Resistance)**<br>`press_resistance` | % | Lu à travers « Sorties de pression » : Pressions subies sans perte dans les 5 s | rapport | tracking | carte et chaleur des pressions, PPDA | couvert : `press_escape_rate` |
| **Fréquence de pression (Pressing Intensity)**<br>`pressing_intensity` | par min | Lu à travers « Fréquence de pression » : Pressions par minute de porteur adverse suivi | rapport | tracking | carte et chaleur des pressions, PPDA | couvert : `pressing_frequency` |
| **Pressions suivies d'une récupération (Forced Turnovers)**<br>`forced_turnovers` | nombre | Lu à travers « Pressions suivies d'une récupération » : Pression suivie d'une récupération de l'équipe dans les 5 s | comptage | tracking | carte et chaleur des pressions, PPDA | couvert : `successful_pressures` |
| **Pressions à plusieurs (Pressing Coordination)**<br>`pressing_coordination` | nombre | Lu à travers « Pressions à plusieurs » : Pressions où un partenaire presse le même porteur en même temps | comptage | tracking | carte et chaleur des pressions, PPDA | couvert : `collective_pressures` |
| **Distance au porteur (Pressing Distance)**<br>`pressing_distance` | m | Lu à travers « Distance au porteur » : Distance du joueur le plus proche du porteur adverse | moyenne | tracking | carte et chaleur des pressions, PPDA | couvert : `distance_to_ball_carrier` |
| **Lignes de passe fermées (Cover Shadow Efficiency)**<br>`cover_shadow_efficiency` | % | Lu à travers « Lignes de passe fermées » : Lignes de passe adverses coupées par un joueur | part des lignes ballon-partenaire (35 m au plus) à moins de 1,5 m d'un défenseur | tracking | carte et chaleur des pressions, PPDA | couvert : `passing_lane_denial` |
| **Délai de pression (Pressing Timing)**<br>`pressing_timing` | s | Lu à travers « Délai de pression » : Temps entre la réception adverse et la première pression | moyenne des réceptions pressées | tracking | carte et chaleur des pressions, PPDA | couvert : `time_to_pressure` |
| **Lignes de passe fermées (Cover Shadow)**<br>`cover_shadow` | % | Lu à travers « Lignes de passe fermées » : Lignes de passe adverses coupées par un joueur | part des lignes ballon-partenaire (35 m au plus) à moins de 1,5 m d'un défenseur | tracking | carte et chaleur des pressions, PPDA | couvert : `passing_lane_denial` |
| **Pressions (Forward Defending)**<br>`forward_defending` | nombre | Lu à travers « Pressions » : Joueur à 3 m au plus du porteur adverse pendant 0,3 s | détection sur les positions | tracking | carte et chaleur des pressions, PPDA | couvert : `pressures` |
| **Contre-pressions (Counterpressing)**<br>`counterpressing` | nombre | Lu à travers « Contre-pressions » : Pressions dans les 5 s après la perte | comptage | tracking | carte et chaleur des pressions, PPDA | couvert : `counterpressures` |
| **Pressions (Pressing Contribution)**<br>`pressing_contribution` | nombre | Lu à travers « Pressions » : Joueur à 3 m au plus du porteur adverse pendant 0,3 s | détection sur les positions | tracking | carte et chaleur des pressions, PPDA | couvert : `pressures` |
| **Pressions suivies d'une récupération (Pressing Success)**<br>`pressing_success` | nombre | Lu à travers « Pressions suivies d'une récupération » : Pression suivie d'une récupération de l'équipe dans les 5 s | comptage | tracking | carte et chaleur des pressions, PPDA | couvert : `successful_pressures` |
| **Contre-pressions (Defensive Transition Contribution)**<br>`defensive_transition_contribution` | nombre | Lu à travers « Contre-pressions » : Pressions dans les 5 s après la perte | comptage | tracking | carte et chaleur des pressions, PPDA | couvert : `counterpressures` |

## Collectif et joueur · défense

**Intérêt** : voir ce que l'on récupère, ce que l'on concède et où  
**Données** : actions codées avec lieu (evenements.csv) ; positions pour les présences par zone  
**Valide si** : tous les duels et récupérations de l'intervalle codés  
**Limites** : peu de tacles peut venir d'un bon placement ; une présence dans une zone n'est pas une action  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Ballons gagnés haut**<br>`high_turnovers` | nombre | Possessions gagnées à 40 m du but adverse au plus | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Récupérations**<br>`recoveries` | nombre | Récupérations codées | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Ballons récupérés**<br>`ball_recoveries` | nombre | Récupérations du joueur | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Hauteur de récupération**<br>`recovery_height` | m | Distance moyenne des récupérations à notre but | moyenne | données événementielles | carte des récupérations, actions défensives | calculé |
| **Interceptions**<br>`interceptions` | nombre | Interceptions codées | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Tacles**<br>`tackles` | nombre | Tacles codés | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Tacles gagnés**<br>`successful_tackles` | nombre | Tacles qui gagnent le ballon | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Dégagements**<br>`clearances` | nombre | Dégagements codés | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Fautes**<br>`fouls_committed` | nombre | Fautes commises | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Duels défensifs**<br>`defensive_duels` | nombre | Duels quand l'adversaire a le ballon | selon la possession au moment du duel | données événementielles | carte des récupérations, actions défensives | calculé |
| **Duels défensifs gagnés**<br>`defensive_duel_success` | % | Part gagnée | rapport | données événementielles | carte des récupérations, actions défensives | calculé |
| **Duels offensifs**<br>`offensive_duels` | nombre | Duels quand nous avons le ballon | selon la possession | données événementielles | carte des récupérations, actions défensives | calculé |
| **Duels offensifs gagnés**<br>`offensive_duel_success` | % | Part gagnée | rapport | données événementielles | carte des récupérations, actions défensives | calculé |
| **Duels aériens**<br>`aerial_duels` | nombre | Duels marqués « aérien » | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Duels aériens gagnés**<br>`aerial_duels_won` | nombre | Duels aériens gagnés | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Réussite aérienne**<br>`aerial_duel_success` | % | Part gagnée | rapport | données événementielles | carte des récupérations, actions défensives | calculé |
| **Tacles ajustés**<br>`possession_adjusted_tackles` | nombre | Tacles ramenés à 50 % de possession adverse | tacles × 0,5 / part de possession adverse, à partir de 10 min | données événementielles | carte des récupérations, actions défensives | calculé |
| **Interceptions ajustées**<br>`possession_adjusted_interceptions` | nombre | Interceptions ramenées à 50 % de possession adverse | même calcul | données événementielles | carte des récupérations, actions défensives | calculé |
| **Tirs concédés**<br>`shots_conceded` | nombre | Tirs adverses | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Tirs cadrés concédés**<br>`shots_on_target_conceded` | nombre | Tirs cadrés adverses | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Grosses occasions concédées**<br>`big_chances_conceded` | nombre | Grosses occasions adverses | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **xG concédés**<br>`expected_goals_against_xga` | buts | xG adverses | somme | données événementielles | carte des récupérations, actions défensives | calculé |
| **xT concédé**<br>`expected_threat_against_xta` | buts | Menace créée par les passes adverses | somme | données événementielles | carte des récupérations, actions défensives | calculé |
| **Entrées dans notre surface**<br>`box_entries_allowed` | nombre | Entrées adverses par la passe | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Entrées dans notre dernier tiers**<br>`final_third_entries_allowed` | nombre | Entrées adverses par la passe | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Passes progressives concédées**<br>`progressive_passes_allowed` | nombre | Passes progressives adverses | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Conduites progressives concédées**<br>`progressive_carries_allowed` | nombre | Conduites progressives adverses | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Lignes cassées par l'adversaire**<br>`defensive_line_breaks_allowed` | nombre | Passes adverses qui traversent une de nos lignes | comptage | données événementielles | carte des récupérations, actions défensives | calculé |
| **Distance au ballon adverse**<br>`defensive_support` | m | Distance du joueur au ballon, ballon à l'adversaire | moyenne | données événementielles | carte des récupérations, actions défensives | calculé |
| **Distance à l'adversaire le plus proche**<br>`marking_distance` | m | Distance moyenne, ballon à l'adversaire | moyenne | données événementielles | carte des récupérations, actions défensives | calculé |
| **Temps derrière le ballon**<br>`defensive_balance` | % | Temps passé entre le ballon et notre but, ballon à l'adversaire | part des instants | données événementielles | carte des récupérations, actions défensives | calculé |
| **Présence dans l'axe sans ballon**<br>`central_corridor_protection` | % | Temps passé dans l'axe, ballon à l'adversaire | part des instants | données événementielles | carte des récupérations, actions défensives | calculé |
| **Présence en demi-espace sans ballon**<br>`half_space_protection` | % | Temps passé dans un demi-espace, ballon à l'adversaire | part des instants | données événementielles | carte des récupérations, actions défensives | calculé |
| **Présence devant la surface**<br>`zone_14_protection` | % | Temps passé dans la zone 14 devant notre surface | part des instants | données événementielles | carte des récupérations, actions défensives | calculé |
| **Présence dans notre surface**<br>`box_protection` | % | Temps passé dans notre surface, ballon à l'adversaire | part des instants | données événementielles | carte des récupérations, actions défensives | calculé |
| **Courses de repli**<br>`recovery_runs` | nombre | Courses à 14,4 km/h ou plus pendant 1 s, vers notre but de 5 m ou plus, ballon à l'adversaire | détection | données événementielles | carte des récupérations, actions défensives | calculé |
| **Lignes cassées par l'adversaire (Defensive Line Breaks)**<br>`defensive_line_breaks` | nombre | Lu à travers « Lignes cassées par l'adversaire » : Passes adverses qui traversent une de nos lignes | comptage | données événementielles | carte des récupérations, actions défensives | couvert : `defensive_line_breaks_allowed` |
| **Courses de repli (Defensive Recovery Runs)**<br>`defensive_recovery_runs` | nombre | Lu à travers « Courses de repli » : Courses à 14,4 km/h ou plus pendant 1 s, vers notre but de 5 m ou plus, ballon à l'adversaire | détection | données événementielles | carte des récupérations, actions défensives | couvert : `recovery_runs` |
| **Duels offensifs gagnés (Offensive Duels Won)**<br>`offensive_duels_won` | % | Lu à travers « Duels offensifs gagnés » : Part gagnée | rapport | données événementielles | carte des récupérations, actions défensives | couvert : `offensive_duel_success` |
| **Duels défensifs gagnés (Defensive Duels Won)**<br>`defensive_duels_won` | % | Lu à travers « Duels défensifs gagnés » : Part gagnée | rapport | données événementielles | carte des récupérations, actions défensives | couvert : `defensive_duel_success` |
| **Temps derrière le ballon (Defensive Positioning)**<br>`defensive_positioning` | % | Lu à travers « Temps derrière le ballon » : Temps passé entre le ballon et notre but, ballon à l'adversaire | part des instants | données événementielles | carte des récupérations, actions défensives | couvert : `defensive_balance` |
| **Distance au ballon adverse (Defensive Compactness Contribution)**<br>`defensive_compactness_contribution` | m | Lu à travers « Distance au ballon adverse » : Distance du joueur au ballon, ballon à l'adversaire | moyenne | données événementielles | carte des récupérations, actions défensives | couvert : `defensive_support` |
| **Temps derrière le ballon (Depth Protection)**<br>`depth_protection` | % | Lu à travers « Temps derrière le ballon » : Temps passé entre le ballon et notre but, ballon à l'adversaire | part des instants | données événementielles | carte des récupérations, actions défensives | couvert : `defensive_balance` |
| **Distance à l'adversaire le plus proche (Opponent Tracking)**<br>`opponent_tracking` | m | Lu à travers « Distance à l'adversaire le plus proche » : Distance moyenne, ballon à l'adversaire | moyenne | données événementielles | carte des récupérations, actions défensives | couvert : `marking_distance` |
| **Duels défensifs gagnés (Defensive One-v-One)**<br>`defensive_one_v_one` | % | Lu à travers « Duels défensifs gagnés » : Part gagnée | rapport | données événementielles | carte des récupérations, actions défensives | couvert : `defensive_duel_success` |

**Intérêt** : voir ce que l'on récupère, ce que l'on concède et où  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : tous les duels et récupérations de l'intervalle codés  
**Limites** : peu de tacles peut venir d'un bon placement ; une présence dans une zone n'est pas une action  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Erreurs défensives**<br>`defensive_errors` | nombre | Action qui donne directement une occasion ; jugement de l'entraîneur | comptage à la main | annotation vidéo | carte des récupérations, actions défensives | annotation |
| **Anticipation défensive**<br>`defensive_anticipation` | nombre | Interception ou couverture engagée avant la passe | comptage à la main | annotation vidéo | carte des récupérations, actions défensives | annotation |
| **Respect de la ligne**<br>`defensive_line_compliance` | % | Séquences où le joueur reste aligné selon la consigne de l'entraîneur | comptage à la main | annotation vidéo | carte des récupérations, actions défensives | annotation |
| **Coordination de la ligne**<br>`defensive_line_coordination` | % | Montées et reculs faits ensemble | comptage à la main | annotation vidéo | carte des récupérations, actions défensives | annotation |
| **Tirs ou passes contrés**<br>`blocks` | nombre | Ballons bloqués par le corps | comptage à la main | annotation vidéo | carte des récupérations, actions défensives | annotation |

**Intérêt** : voir ce que l'on récupère, ce que l'on concède et où  
**Données** : modèle défensif appris sur des positions complètes de nombreux matchs  
**Valide si** : tous les duels et récupérations de l'intervalle codés  
**Limites** : peu de tacles peut venir d'un bon placement ; une présence dans une zone n'est pas une action  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **xT évité**<br>`xt_prevented` | buts | Menace que son action défensive a empêchée | impossible aujourd'hui | indisponible | carte des récupérations, actions défensives | donnée absente |
| **xG évité**<br>`xg_prevented` | buts | xG que son action défensive a empêché | impossible aujourd'hui | indisponible | carte des récupérations, actions défensives | donnée absente |

## Collectif · transitions

**Intérêt** : juger la réaction à la perte et l'usage des récupérations  
**Données** : possessions codées, actions codées avec lieu (evenements.csv), positions pour les placements  
**Valide si** : possessions codées sans trou ; 10 pertes pour un pourcentage  
**Limites** : la fin de l'extrait coupe des fenêtres : elles sont exclues du calcul ; peu de pertes sur un extrait court  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, coach-adjoint, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Récupération en 3 s**<br>`3_second_recovery_rate` | % | Ballons repris en 3 s après la perte | repris / pertes observables | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Récupération en 5 s**<br>`5_second_recovery_rate` | % | Ballons repris en 5 s | repris / pertes observables | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Récupération en 8 s**<br>`8_second_recovery_rate` | % | Ballons repris en 8 s | repris / pertes observables | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Récupération en 10 s**<br>`10_second_recovery_rate` | % | Ballons repris en 10 s | repris / pertes observables | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Temps de récupération**<br>`time_to_recover` | s | Temps entre perte et reprise du ballon | médiane des ballons repris | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Pertes suivies d'une contre-pression**<br>`counterpressing_count` | nombre | Pertes suivies d'une pression en 5 s | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Contre-pressing réussi**<br>`counterpressing_success` | % | Pertes pressées dont le ballon est repris en 5 s | rapport | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Intensité du contre-pressing**<br>`counterpressing_intensity` | pressions/perte | Pressions dans les 5 s par perte | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Joueurs autour de la perte**<br>`players_around_ball_loss` | joueurs | Partenaires à 10 m au plus du lieu de perte | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Rapport de force à la perte**<br>`numerical_balance_at_loss` | joueurs | Nous moins eux à 15 m au plus | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Équilibre préventif à la perte**<br>`rest_defence_at_loss` | joueurs | Nos joueurs moins les leurs derrière le ballon | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Resserrement à la perte**<br>`distance_between_players_at_ball_loss` | m | Distance moyenne des quatre plus proches du ballon | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Danger des pertes**<br>`transition_vulnerability` | buts | Buts attendus adverses dans les 15 s selon le lieu de perte | grille apprise, moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Temps de réorganisation**<br>`time_to_reorganise` | s | Temps pour avoir sept joueurs derrière le ballon | moyenne des pertes où cela arrive en 20 s | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Première passe réussie**<br>`first_pass_success` | % | Première action après récupération, si c'est une passe | rapport | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Direction de la première passe**<br>`first_pass_direction` | texte | Avant, latérale ou arrière | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Contre-attaques**<br>`counterattack_count` | nombre | Dernier tiers atteint et 20 m gagnés en 15 s après récupération | règle | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Contre-attaques réussies**<br>`counterattack_success_rate` | % | Contre-attaques qui donnent un tir ou une entrée dans la surface | rapport | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Vitesse des contre-attaques**<br>`counterattack_speed` | m/s | Mètres gagnés par seconde | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Durée des contre-attaques**<br>`counterattack_duration` | s | Temps jusqu'au point le plus haut | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Distance des contre-attaques**<br>`counterattack_distance` | m | Mètres gagnés vers le but | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Contre-attaques concédées**<br>`counterattacks_conceded` | nombre | Contre-attaques adverses | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Temps jusqu'au tir**<br>`time_to_shot` | s | Entre récupération et tir, en 15 s | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Temps jusqu'à la surface**<br>`time_to_box_entry` | s | Entre récupération et entrée dans la surface | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Temps jusqu'au dernier tiers**<br>`time_to_final_third_entry` | s | Entre récupération et dernier tiers | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Solutions vers l'avant à la récupération**<br>`forward_options_after_recovery` | joueurs | Partenaires atteignables à 70 % ou plus, 2 m devant | modèle xPass, moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Joueurs devant le ballon à la récupération**<br>`players_ahead_of_ball_at_recovery` | joueurs | Comptage | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Rapport de force devant le ballon**<br>`numerical_superiority_after_recovery` | joueurs | Nous moins eux devant le ballon à la récupération | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Actions progressives après récupération**<br>`progressive_actions_after_recovery` | nombre | Par récupération, en 15 s | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Tirs après récupération**<br>`shots_after_recovery` | nombre | Tirs dans les 15 s | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Buts après récupération**<br>`goals_after_recovery` | nombre | Buts dans les 15 s | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Tirs concédés après perte**<br>`shots_conceded_after_loss` | nombre | Tirs adverses dans les 15 s | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Buts concédés après perte**<br>`goals_conceded_after_loss` | nombre | Buts adverses dans les 15 s | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **xT en transition**<br>`transition_xt` | buts | Menace créée dans les 15 s après récupération | somme | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **xT concédé en transition**<br>`transition_xta` | buts | Menace adverse dans les 15 s après notre perte | somme | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **xG en transition**<br>`transition_xg` | buts | xG des tirs dans les 15 s | somme | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **xG concédés en transition**<br>`transition_xga` | buts | xG adverses dans les 15 s | somme | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Rendement des récupérations**<br>`transition_efficiency` | buts | xT créé par récupération | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | calculé |
| **Direction de la première passe (First Pass After Recovery)**<br>`first_pass_after_recovery` | texte | Lu à travers « Direction de la première passe » : Avant, latérale ou arrière | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | couvert : `first_pass_direction` |
| **Équilibre préventif à la perte (Defensive Balance at Loss)**<br>`defensive_balance_at_loss` | joueurs | Lu à travers « Équilibre préventif à la perte » : Nos joueurs moins les leurs derrière le ballon | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | couvert : `rest_defence_at_loss` |
| **Temps de réorganisation (Time to Defensive Stability)**<br>`time_to_defensive_stability` | s | Lu à travers « Temps de réorganisation » : Temps pour avoir sept joueurs derrière le ballon | moyenne des pertes où cela arrive en 20 s | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | couvert : `time_to_reorganise` |
| **Contre-attaques concédées (Counterattack Exposure)**<br>`counterattack_exposure` | nombre | Lu à travers « Contre-attaques concédées » : Contre-attaques adverses | comptage | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | couvert : `counterattacks_conceded` |
| **Équilibre préventif à la perte (Balance at Ball Loss)**<br>`balance_at_ball_loss` | joueurs | Lu à travers « Équilibre préventif à la perte » : Nos joueurs moins les leurs derrière le ballon | moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | couvert : `rest_defence_at_loss` |
| **Danger des pertes (Risque collectif)**<br>`risque_collectif` | buts | Lu à travers « Danger des pertes » : Buts attendus adverses dans les 15 s selon le lieu de perte | grille apprise, moyenne | données événementielles | carte des pertes, contre-attaques, rejeu à la perte | couvert : `transition_vulnerability` |

## Collectif · réseau de passes

**Intérêt** : voir qui relie l'équipe et de qui elle dépend  
**Données** : passes réussies avec passeur et receveur identifiés  
**Valide si** : 5 joueurs et 10 passes au moins ; un remplacement change le réseau  
**Limites** : un joueur central n'est pas un meilleur joueur ; le réseau ignore les appels non servis  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, analyste-individuel, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Densité du réseau**<br>`pass_network_density` | 0 à 1 | Relations utilisées sur relations possibles | liens / (n × (n − 1)) | données événementielles | réseau, matrice des passes | calculé |
| **Réciprocité**<br>`pass_reciprocity` | 0 à 1 | Part des relations dans les deux sens | liens réciproques / liens | données événementielles | réseau, matrice des passes | calculé |
| **Triangles**<br>`passing_triangles` | nombre | Trios de joueurs tous reliés | trace(A³) / 6 | données événementielles | réseau, matrice des passes | calculé |
| **Regroupement moyen**<br>`clustering_coefficient` | 0 à 1 | Tendance des partenaires d'un joueur à se passer le ballon | moyenne des coefficients locaux | données événementielles | réseau, matrice des passes | calculé |
| **Regroupement du joueur**<br>`network_clustering` | 0 à 1 | Part de ses partenaires reliés entre eux | coefficient local | données événementielles | réseau, matrice des passes | calculé |
| **Modularité**<br>`network_modularity` | indice | Présence de sous-groupes | modularité de Newman, découpage glouton | données événementielles | réseau, matrice des passes | calculé |
| **Connexité**<br>`network_connectivity` | 0 à 1 | Paires reliées par un chemin de passes | paires reliées / paires | données événementielles | réseau, matrice des passes | calculé |
| **Dépendance à un joueur**<br>`network_dependency` | 0 à 1 | Part des passes qui passent par le joueur le plus sollicité | maximum des parts | données événementielles | réseau, matrice des passes | calculé |
| **Concentration**<br>`passing_concentration_index` | 0 à 1 | Inégalité des volumes | somme des parts au carré (Herfindahl) | données événementielles | réseau, matrice des passes | calculé |
| **Prévisibilité**<br>`passing_predictability` | 0 à 1 | Concentration sur peu de relations | 1 − entropie des relations / entropie maximale | données événementielles | réseau, matrice des passes | calculé |
| **xT du réseau**<br>`network_xt` | buts | Menace créée par les passes réussies entre joueurs identifiés | somme | données événementielles | réseau, matrice des passes | calculé |
| **Partenaires préférés**<br>`preferred_passing_partners` | texte | Paires qui échangent le plus | comptage dans les deux sens | données événementielles | réseau, matrice des passes | calculé |
| **Relations les plus menaçantes**<br>`high_value_passing_relationships` | texte | Relations qui créent le plus d'xT | somme par relation | données événementielles | réseau, matrice des passes | calculé |
| **Relations progressives**<br>`progressive_passing_relationships` | texte | Relations avec le plus de passes progressives | comptage | données événementielles | réseau, matrice des passes | calculé |
| **Partenaires reliés**<br>`degree_centrality` | nombre | Liens entrants et sortants du joueur | degré | données événementielles | réseau, matrice des passes | calculé |
| **Partenaires qui le trouvent**<br>`in_degree_centrality` | nombre | Liens entrants | degré entrant | données événementielles | réseau, matrice des passes | calculé |
| **Partenaires qu'il trouve**<br>`out_degree_centrality` | nombre | Liens sortants | degré sortant | données événementielles | réseau, matrice des passes | calculé |
| **Volume de passes échangées**<br>`weighted_degree_centrality` | nombre | Passes données et reçues | degré pondéré | données événementielles | réseau, matrice des passes | calculé |
| **Rôle d'intermédiaire**<br>`betweenness_centrality` | 0 à 1 | Part des plus courts chemins qui passent par lui | algorithme de Brandes | données événementielles | réseau, matrice des passes | calculé |
| **Proximité dans le réseau**<br>`closeness_centrality` | indice | Inverse de la distance moyenne aux autres | plus courts chemins | données événementielles | réseau, matrice des passes | calculé |
| **Lien aux joueurs importants**<br>`eigenvector_centrality` | 0 à 1 | Importance pondérée par celle de ses partenaires | vecteur propre principal | données événementielles | réseau, matrice des passes | calculé |
| **PageRank**<br>`pagerank` | 0 à 1 | Probabilité que le ballon passe par lui | marche aléatoire, amortissement 0,85 | données événementielles | réseau, matrice des passes | calculé |
| **Isolement**<br>`player_isolation_index` | 0 à 1 | Écart au volume moyen de passes | 1 − part × nombre de joueurs, borné à 0 | données événementielles | réseau, matrice des passes | calculé |
| **Évolution du réseau**<br>`passing_network_evolution` | texte | Densité et dépendance par mi-temps | 30 passes par mi-temps au moins | données événementielles | réseau, matrice des passes | calculé |
| **Partenaires reliés (Player Connectivity)**<br>`player_connectivity` | nombre | Lu à travers « Partenaires reliés » : Liens entrants et sortants du joueur | degré | données événementielles | réseau, matrice des passes | couvert : `degree_centrality` |
| **Partenaires préférés (Passing Relationship Strength)**<br>`passing_relationship_strength` | texte | Lu à travers « Partenaires préférés » : Paires qui échangent le plus | comptage dans les deux sens | données événementielles | réseau, matrice des passes | couvert : `preferred_passing_partners` |
| **Rôle d'intermédiaire (Passing Network Centrality)**<br>`passing_network_centrality` | 0 à 1 | Lu à travers « Rôle d'intermédiaire » : Part des plus courts chemins qui passent par lui | algorithme de Brandes | données événementielles | réseau, matrice des passes | couvert : `betweenness_centrality` |
| **Partenaires reliés (Collective Connectivity)**<br>`collective_connectivity` | nombre | Lu à travers « Partenaires reliés » : Liens entrants et sortants du joueur | degré | données événementielles | réseau, matrice des passes | couvert : `degree_centrality` |
| **Partenaires reliés (Offensive Connectivity)**<br>`offensive_connectivity` | nombre | Lu à travers « Partenaires reliés » : Liens entrants et sortants du joueur | degré | données événementielles | réseau, matrice des passes | couvert : `degree_centrality` |
| **Partenaires préférés (Link-Up Play)**<br>`link_up_play` | texte | Lu à travers « Partenaires préférés » : Paires qui échangent le plus | comptage dans les deux sens | données événementielles | réseau, matrice des passes | couvert : `preferred_passing_partners` |
| **Rôle d'intermédiaire (Centralité)**<br>`centralite` | 0 à 1 | Lu à travers « Rôle d'intermédiaire » : Part des plus courts chemins qui passent par lui | algorithme de Brandes | données événementielles | réseau, matrice des passes | couvert : `betweenness_centrality` |
| **Volume de passes échangées (Volume de passes)**<br>`volume_de_passes` | nombre | Lu à travers « Volume de passes échangées » : Passes données et reçues | degré pondéré | données événementielles | réseau, matrice des passes | couvert : `weighted_degree_centrality` |
| **Partenaires préférés (Fréquence des relations)**<br>`frequence_des_relations` | texte | Lu à travers « Partenaires préférés » : Paires qui échangent le plus | comptage dans les deux sens | données événementielles | réseau, matrice des passes | couvert : `preferred_passing_partners` |
| **PageRank (Les joueurs centraux dans la circulation)**<br>`les_joueurs_centraux_dans_la_circulation` | 0 à 1 | Lu à travers « PageRank » : Probabilité que le ballon passe par lui | marche aléatoire, amortissement 0,85 | données événementielles | réseau, matrice des passes | couvert : `pagerank` |
| **Rôle d'intermédiaire (Les joueurs servant d'intermédiaires)**<br>`les_joueurs_servant_d_intermediaires` | 0 à 1 | Lu à travers « Rôle d'intermédiaire » : Part des plus courts chemins qui passent par lui | algorithme de Brandes | données événementielles | réseau, matrice des passes | couvert : `betweenness_centrality` |
| **Isolement (Les joueurs insuffisamment connectés)**<br>`les_joueurs_insuffisamment_connectes` | 0 à 1 | Lu à travers « Isolement » : Écart au volume moyen de passes | 1 − part × nombre de joueurs, borné à 0 | données événementielles | réseau, matrice des passes | couvert : `player_isolation_index` |
| **Partenaires préférés (Les relations préférentielles)**<br>`les_relations_preferentielles` | texte | Lu à travers « Partenaires préférés » : Paires qui échangent le plus | comptage dans les deux sens | données événementielles | réseau, matrice des passes | couvert : `preferred_passing_partners` |
| **Triangles (Les triangles relationnels)**<br>`les_triangles_relationnels` | nombre | Lu à travers « Triangles » : Trios de joueurs tous reliés | trace(A³) / 6 | données événementielles | réseau, matrice des passes | couvert : `passing_triangles` |
| **Relations progressives (Les circuits de progression)**<br>`les_circuits_de_progression` | texte | Lu à travers « Relations progressives » : Relations avec le plus de passes progressives | comptage | données événementielles | réseau, matrice des passes | couvert : `progressive_passing_relationships` |
| **Dépendance à un joueur (Les dépendances excessives)**<br>`les_dependances_excessives` | 0 à 1 | Lu à travers « Dépendance à un joueur » : Part des passes qui passent par le joueur le plus sollicité | maximum des parts | données événementielles | réseau, matrice des passes | couvert : `network_dependency` |
| **Relations les plus menaçantes (Les relations générant le plus de danger)**<br>`les_relations_generant_le_plus_de_danger` | texte | Lu à travers « Relations les plus menaçantes » : Relations qui créent le plus d'xT | somme par relation | données événementielles | réseau, matrice des passes | couvert : `high_value_passing_relationships` |

## Physique · équipe et joueur

**Intérêt** : relier les efforts à ce qu'ils servent dans le jeu  
**Données** : positions suivies sans saut  
**Valide si** : joueur suivi 5 s au moins, hors joueurs exclus ; pointes : suivi continu sur toute la fenêtre  
**Limites** : estimation vidéo, jamais comparable à un GPS ; aucune conclusion médicale ; courir plus n'est pas mieux jouer  
**Responsable** : `analyste-donnees`, utilisé par analyste-individuel, coach-adjoint, analyste-tactique

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Distance**<br>`total_distance` | m | Distance parcourue sur le temps suivi | somme des déplacements lissés | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance par minute**<br>`distance_per_minute` | m/min | Distance rapportée au temps suivi | distance / minutes | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Vitesse moyenne**<br>`average_speed` | km/h | Moyenne des vitesses | moyenne | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Vitesse médiane**<br>`median_speed` | km/h | Vitesse dépassée la moitié du temps | médiane | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Vitesse maximale**<br>`maximum_speed` | km/h | Plus haute vitesse tenue 1 s | maximum de la moyenne glissante | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de 0 à 7 km/h**<br>`zone_1` | m | Marche | somme par zone | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de 7 à 14 km/h**<br>`zone_2` | m | Course lente | somme par zone | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de 14 à 19,8 km/h**<br>`zone_3` | m | Course soutenue | somme par zone | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de 19,8 à 25,2 km/h**<br>`zone_4` | m | Course rapide | somme par zone | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance au-dessus de 25,2 km/h**<br>`zone_5` | m | Sprint | somme par zone | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance à haute vitesse**<br>`high_speed_running_distance` | m | Distance au-dessus de 19,8 km/h | zones 4 et 5 | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Courses rapides**<br>`high_speed_running_count` | nombre | Passages au-dessus de 19,8 km/h pendant 1 s | détection | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints**<br>`sprint_count` | nombre | Passages au-dessus du seuil de sprint pendant 1 s | détection | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance en sprint**<br>`sprint_distance` | m | Distance pendant les sprints | somme | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Accélérations**<br>`accelerations` | nombre | Au-dessus de 2,5 m/s² pendant 0,6 s | détection | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Freinages**<br>`decelerations` | nombre | Au-dessous de −2,5 m/s² pendant 0,6 s | détection | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints répétés**<br>`repeated_sprint_efforts` | nombre | Trois sprints séparés de 30 s au plus | détection | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Temps entre deux sprints**<br>`sprint_recovery_time` | s | Médiane des intervalles | médiane | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Minute la plus exigeante**<br>`peak_1_minute_demands` | m/min | Plus grande distance en 1 min | fenêtre glissante | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **3 minutes les plus exigeantes**<br>`peak_3_minute_demands` | m/min | Plus grande distance en 3 min | fenêtre glissante | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **5 minutes les plus exigeantes**<br>`peak_5_minute_demands` | m/min | Plus grande distance en 5 min | fenêtre glissante | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **10 minutes les plus exigeantes**<br>`peak_10_minute_demands` | m/min | Plus grande distance en 10 min | fenêtre glissante | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance avec ballon**<br>`in_possession_distance` | m | Distance pendant nos possessions | somme filtrée | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance sans ballon**<br>`out_of_possession_distance` | m | Distance pendant les possessions adverses | somme filtrée | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance en transition offensive**<br>`offensive_transition_distance` | m | Distance dans les 15 s après récupération | somme filtrée | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance en transition défensive**<br>`defensive_transition_distance` | m | Distance dans les 15 s après perte | somme filtrée | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance en contre-pressing**<br>`counterpressing_distance` | m | Distance dans les 5 s après perte | somme filtrée | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de repli**<br>`recovery_run_distance` | m | Distance des courses de repli | somme | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de repli en sprint**<br>`recovery_sprint_distance` | m | Sprints vers notre but, ballon à l'adversaire | somme | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Baisse physique**<br>`physical_output_decline` | % | Écart de m/min entre premier et dernier quart d'heure | à partir de 45 min suivies | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints avec ballon à l'équipe**<br>`offensive_sprint` | nombre | Sprints pendant nos possessions | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints sans ballon**<br>`defensive_sprint` | nombre | Sprints pendant les possessions adverses | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints de pression**<br>`pressing_sprint` | nombre | Sprints suivis d'une pression | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints de contre-pression**<br>`counterpressing_sprint` | nombre | Sprints de pression dans les 5 s après perte | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints de repli**<br>`recovery_sprint` | nombre | Sprints vers notre but, ballon à l'adversaire | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints en transition**<br>`transition_sprint` | nombre | Sprints dans les 15 s après un changement de possession | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints en conduite**<br>`ball_carrying_sprint` | nombre | Sprints du porteur | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints dans le dos**<br>`depth_run_sprint` | nombre | Sprints qui finissent derrière la dernière ligne | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints en dédoublement extérieur**<br>`overlap_sprint` | nombre | Sprints qui dépassent le porteur par l'extérieur | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Sprints en dédoublement intérieur**<br>`underlap_sprint` | nombre | Sprints qui dépassent le porteur par l'intérieur | comptage | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de dédoublement extérieur**<br>`overlap_distance` | m | Longueur de ces courses | somme | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Distance de dédoublement intérieur**<br>`underlap_distance` | m | Longueur de ces courses | somme | tracking | distances par zone, minute la plus exigeante, sprints | calculé |
| **Accélération maximale**<br>`maximum_acceleration` | m/s² | Plus haute accélération tenue 0,6 s ; à la limite de ce que la vidéo mesure | à programmer | tracking | distances par zone, minute la plus exigeante, sprints | à développer |
| **Freinage maximal**<br>`maximum_deceleration` | m/s² | Plus fort freinage tenu 0,6 s | à programmer | tracking | distances par zone, minute la plus exigeante, sprints | à développer |
| **Profil d'accélération**<br>`acceleration_profile` | graphique | Accélération maximale selon la vitesse de départ | à programmer | tracking | distances par zone, minute la plus exigeante, sprints | à développer |
| **Profil de freinage**<br>`deceleration_profile` | graphique | Freinage maximal selon la vitesse de départ | à programmer | tracking | distances par zone, minute la plus exigeante, sprints | à développer |
| **Indice de fatigue**<br>`fatigue_proxy` | % | Évolution des pointes et des accélérations au fil du match ; un indice, jamais un diagnostic | à programmer | tracking | distances par zone, minute la plus exigeante, sprints | à développer |
| **Courses rapides (High Intensity Efforts)**<br>`high_intensity_efforts` | nombre | Lu à travers « Courses rapides » : Passages au-dessus de 19,8 km/h pendant 1 s | détection | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `high_speed_running_count` |
| **Accélérations (Explosive Efforts)**<br>`explosive_efforts` | nombre | Lu à travers « Accélérations » : Au-dessus de 2,5 m/s² pendant 0,6 s | détection | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `accelerations` |
| **Minute la plus exigeante (Peak Demands)**<br>`peak_demands` | m/min | Lu à travers « Minute la plus exigeante » : Plus grande distance en 1 min | fenêtre glissante | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `peak_1_minute_demands` |
| **Baisse physique (Intensity Drop)**<br>`intensity_drop` | % | Lu à travers « Baisse physique » : Écart de m/min entre premier et dernier quart d'heure | à partir de 45 min suivies | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `physical_output_decline` |
| **Baisse physique (Physical Output Evolution)**<br>`physical_output_evolution` | % | Lu à travers « Baisse physique » : Écart de m/min entre premier et dernier quart d'heure | à partir de 45 min suivies | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `physical_output_decline` |
| **Sprints avec ballon à l'équipe (Tactical Sprint Classification)**<br>`tactical_sprint_classification` | nombre | Lu à travers « Sprints avec ballon à l'équipe » : Sprints pendant nos possessions | comptage | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `offensive_sprint` |
| **Distance à haute vitesse (High-Speed Running)**<br>`high_speed_running` | m | Lu à travers « Distance à haute vitesse » : Distance au-dessus de 19,8 km/h | zones 4 et 5 | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `high_speed_running_distance` |
| **Sprints en transition (Offensive Transition Contribution)**<br>`offensive_transition_contribution` | nombre | Lu à travers « Sprints en transition » : Sprints dans les 15 s après un changement de possession | comptage | tracking | distances par zone, minute la plus exigeante, sprints | couvert : `transition_sprint` |

**Intérêt** : relier les efforts à ce qu'ils servent dans le jeu  
**Données** : résultat d'un test physique individuel  
**Valide si** : joueur suivi 5 s au moins, hors joueurs exclus ; pointes : suivi continu sur toute la fenêtre  
**Limites** : estimation vidéo, jamais comparable à un GPS ; aucune conclusion médicale ; courir plus n'est pas mieux jouer  
**Responsable** : `analyste-donnees`, utilisé par analyste-individuel, coach-adjoint, analyste-tactique

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Capacité à répéter les sprints**<br>`repeated_sprint_ability` | % | Perte de vitesse sur un test de sprints répétés | impossible aujourd'hui | indisponible | distances par zone, minute la plus exigeante, sprints | donnée absente |

**Intérêt** : relier les efforts à ce qu'ils servent dans le jeu  
**Données** : GPS à 10 Hz ou plus ; l'accélération lue en vidéo est trop bruitée  
**Valide si** : joueur suivi 5 s au moins, hors joueurs exclus ; pointes : suivi continu sur toute la fenêtre  
**Limites** : estimation vidéo, jamais comparable à un GPS ; aucune conclusion médicale ; courir plus n'est pas mieux jouer  
**Responsable** : `analyste-donnees`, utilisé par analyste-individuel, coach-adjoint, analyste-tactique

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Puissance métabolique**<br>`metabolic_power_estimation` | W/kg | Estimation de di Prampero à partir de la vitesse et de l'accélération | impossible aujourd'hui | indisponible | distances par zone, minute la plus exigeante, sprints | donnée absente |

**Intérêt** : relier les efforts à ce qu'ils servent dans le jeu  
**Données** : GPS à 10 Hz ou plus  
**Valide si** : joueur suivi 5 s au moins, hors joueurs exclus ; pointes : suivi continu sur toute la fenêtre  
**Limites** : estimation vidéo, jamais comparable à un GPS ; aucune conclusion médicale ; courir plus n'est pas mieux jouer  
**Responsable** : `analyste-donnees`, utilisé par analyste-individuel, coach-adjoint, analyste-tactique

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Distance à haute charge métabolique**<br>`high_metabolic_load_distance` | m | Distance au-dessus de 25,5 W/kg | impossible aujourd'hui | indisponible | distances par zone, minute la plus exigeante, sprints | donnée absente |

## Collectif · évolution dans le match

**Intérêt** : repérer quand le match bascule  
**Données** : actions codées sur plusieurs minutes sans coupure ; moments.csv pour score et changements  
**Valide si** : intervalle codé d'au moins quatre fois la fenêtre  
**Limites** : une évolution ne dit pas sa cause : score, fatigue, adversaire et changements se mêlent  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, coach-adjoint, scout-adverse

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **xG glissant, maximum**<br>`rolling_xg` | buts | Plus fort xG sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **xG concédés glissants, maximum**<br>`rolling_xga` | buts | Plus fort xG adverse sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **xT glissant, maximum**<br>`rolling_xt` | buts | Plus fort xT sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **xT concédé glissant, maximum**<br>`rolling_xta` | buts | Plus fort xT adverse sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Possession glissante, maximum**<br>`rolling_possession` | % | Plus forte possession sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Field tilt glissant, maximum**<br>`rolling_field_tilt` | % | Plus fort field tilt sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **PPDA glissant, minimum**<br>`rolling_ppda` | passes/action | Pressing le plus actif sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Momentum**<br>`momentum_index` | buts | xT gagné moins xT concédé | moyenne des fenêtres | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Temps de domination**<br>`dominance_duration` | % | Part du temps où notre xT glissant dépasse l'autre | part des fenêtres | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Selon le score**<br>`game_state_analysis` | texte | Temps et xT quand on mène, à égalité ou mené | découpage par buts codés | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Avant les buts**<br>`pre_goal_behaviour` | buts | xT net dans les 5 min avant un but | moyenne | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Après les buts**<br>`post_goal_behaviour` | buts | xT net dans les 5 min après un but | moyenne | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Après un remplacement**<br>`substitution_impact` | buts | xT net des 10 min après moins celui des 10 min avant | différence | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **Après un changement tactique**<br>`tactical_change_impact` | buts | xT net des 10 min après moins celui des 10 min avant | différence | données événementielles | courbes glissantes, momentum, état du score | calculé |
| **xT glissant, maximum (Possession Value Evolution)**<br>`possession_value_evolution` | buts | Lu à travers « xT glissant, maximum » : Plus fort xT sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | couvert : `rolling_xt` |
| **Momentum (Dominance Index)**<br>`dominance_index` | buts | Lu à travers « Momentum » : xT gagné moins xT concédé | moyenne des fenêtres | données événementielles | courbes glissantes, momentum, état du score | couvert : `momentum_index` |
| **Field tilt glissant, maximum (Territorial Evolution)**<br>`territorial_evolution` | % | Lu à travers « Field tilt glissant, maximum » : Plus fort field tilt sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | couvert : `rolling_field_tilt` |
| **PPDA glissant, minimum (Pressing Evolution)**<br>`pressing_evolution` | passes/action | Lu à travers « PPDA glissant, minimum » : Pressing le plus actif sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | couvert : `rolling_ppda` |
| **xT glissant, maximum (Offensive Threat Evolution)**<br>`offensive_threat_evolution` | buts | Lu à travers « xT glissant, maximum » : Plus fort xT sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | couvert : `rolling_xt` |
| **xT concédé glissant, maximum (Defensive Vulnerability Evolution)**<br>`defensive_vulnerability_evolution` | buts | Lu à travers « xT concédé glissant, maximum » : Plus fort xT adverse sur une fenêtre | fenêtre glissante | données événementielles | courbes glissantes, momentum, état du score | couvert : `rolling_xta` |

## Collectif · coups de pied arrêtés

**Intérêt** : savoir ce que rapportent et coûtent les coups de pied arrêtés  
**Données** : actions marquées « cpa » dans qualificatifs.csv  
**Valide si** : tous les coups de pied de l'intervalle marqués  
**Limites** : peu de cas par match : cumuler plusieurs matchs avant de conclure  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, scout-adverse, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Coups de pied arrêtés**<br>`set_piece_count` | nombre | Nombre par type | comptage du qualificatif « cpa » | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **Tirs par coup de pied arrêté**<br>`shots_per_set_piece` | nombre | Tirs dans les 15 s, même possession | rapport | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **Buts par coup de pied arrêté**<br>`goals_per_set_piece` | nombre | Buts dans les 15 s | rapport | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **xG sur coup de pied arrêté**<br>`set_piece_xg` | buts | xG de ces tirs | somme | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **xG concédés sur coup de pied arrêté**<br>`set_piece_xga` | buts | xG adverses | somme | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **Premier contact gagné**<br>`first_contact_rate` | % | Coups de pied dont on touche le ballon en premier | qualificatif « premier_contact » | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **Second ballon gagné**<br>`second_ball_recovery` | % | Coups de pied dont on récupère le second ballon | qualificatif « second_ballon » | annotation vidéo | cartes des coups de pied, rejeu | calculé |
| **Buts par coup de pied arrêté (Set-Piece Conversion)**<br>`set_piece_conversion` | nombre | Lu à travers « Buts par coup de pied arrêté » : Buts dans les 15 s | rapport | annotation vidéo | cartes des coups de pied, rejeu | couvert : `goals_per_set_piece` |

**Intérêt** : savoir ce que rapportent et coûtent les coups de pied arrêtés  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : tous les coups de pied de l'intervalle marqués  
**Limites** : peu de cas par match : cumuler plusieurs matchs avant de conclure  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, scout-adverse, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Précision du ballon arrêté**<br>`delivery_accuracy` | % | Ballons tombés dans la zone visée ; la zone visée se note avant l'analyse | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Zone de chute**<br>`delivery_zone` | texte | Premier poteau, centre, second poteau, court, hors surface | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Rendement de la zone visée**<br>`target_zone_efficiency` | % | Premiers contacts gagnés quand le ballon tombe dans la zone visée | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Courses et écrans**<br>`runs_and_blocks` | nombre | Écrans qui libèrent un partenaire | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Appels leurres**<br>`decoy_runs` | nombre | Course qui emmène un défenseur hors de la zone visée ; l'intention se confirme avec l'entraîneur | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Positions de départ**<br>`starting_position` | texte | Placement au moment de la frappe | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Positions d'arrivée**<br>`finishing_position` | texte | Placement au premier contact | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Efficacité du marquage**<br>`marking_efficiency` | % | Coups de pied défendus sans premier contact adverse | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Efficacité de la zone**<br>`zonal_marking_efficiency` | % | Même mesure, en zone | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Efficacité de l'individuelle**<br>`man_marking_efficiency` | % | Même mesure, en individuelle | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Efficacité du marquage mixte**<br>`mixed_marking_efficiency` | % | Même mesure, en mixte | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Organisation défensive**<br>`defensive_organisation` | texte | Répartition zone, individuelle, joueurs restés devant | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Organisation offensive**<br>`offensive_organisation` | texte | Répartition dans la surface, au rebond, en protection | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |
| **Réussite des combinaisons**<br>`set_piece_routine_success` | % | Combinaisons préparées qui donnent un tir | comptage à la main | annotation vidéo | cartes des coups de pied, rejeu | annotation |

## Joueur · avec ballon

**Intérêt** : voir ce que le joueur apporte avec le ballon, dans son rôle  
**Données** : actions codées avec lieu (evenements.csv) et numéro identifié  
**Valide si** : numéro lisible ou confirmé ; 10 cas pour un pourcentage  
**Limites** : dépend du rôle, des partenaires et de l'adversaire ; ne jamais classer deux joueurs de rôles différents  
**Responsable** : `analyste-individuel`, utilisé par analyste-donnees, analyste-tactique, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Minutes jouées**<br>`minutes_played` | min | Temps de jeu inscrit dans match.json, clé « minutes » | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Ballons touchés**<br>`touches` | nombre | Actions codées et réceptions | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Passes**<br>`total_passes` | nombre | Passes tentées | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Passes réussies**<br>`successful_passes` | nombre | Passes reçues par un partenaire | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Passes ratées**<br>`failed_passes` | nombre | Passes perdues | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Réussite de passe**<br>`pass_completion` | % | Réussies sur jugeables | rapport | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Réussite attendue**<br>`xpass` | % | Réussite moyenne qu'auraient des professionnels sur ces passes | moyenne du modèle xPass | modèle entraîné | passes du joueur, ballons touchés, profil | calculé |
| **Réussite au-dessus de l'attendu**<br>`pass_completion_above_expected` | points | Écart entre réussite réelle et attendue | réelle − attendue, avec la marge due au hasard | modèle entraîné | passes du joueur, ballons touchés, profil | calculé |
| **Passes sous pression**<br>`passes_under_pressure` | nombre | Passes marquées « pression » | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Réussite sous pression**<br>`pressured_pass_completion` | % | Réussite de ces passes | rapport | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Réussite des passes longues**<br>`long_pass_accuracy` | % | Passes de 25 m et plus | rapport | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Réussite des passes courtes**<br>`short_pass_accuracy` | % | Passes de moins de 25 m | rapport | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Direction des passes**<br>`pass_direction_distribution` | texte | Avant, latérale, arrière | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Conservation du ballon**<br>`ball_retention` | % | Actions avec ballon réussies | réussies / actions jugeables | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Ballons perdus**<br>`turnovers` | nombre | Pertes, passes, conduites et dribbles ratés | comptage sans doublon | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Danger de ses pertes**<br>`dangerous_turnovers` | buts | Buts attendus adverses après ses passes ratées selon le lieu | somme de la grille de danger | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Dribbles tentés**<br>`dribble_attempts` | nombre | Dribbles codés | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Dribbles réussis**<br>`successful_dribbles` | nombre | Dribbles réussis | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Réussite des dribbles**<br>`dribble_success` | % | Part réussie | rapport | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Ballons touchés dans la surface**<br>`box_touches` | nombre | Actions dans la surface adverse | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Passes en une touche**<br>`one_touch_passes` | nombre | Qualificatif « touches » = 1 | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Passes en deux touches**<br>`two_touch_passes` | nombre | Qualificatif « touches » = 2 | comptage | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Pied faible**<br>`weak_foot_usage` | % | Actions du pied faible | qualificatif « pied_faible » | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Pied fort**<br>`strong_foot_usage` | % | Actions du pied fort | qualificatif « pied_faible » | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Temps de balle**<br>`time_on_ball` | s | Entre réception et action suivante | moyenne | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Temps avant l'action**<br>`decision_time` | s | Même intervalle | médiane | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **VAEP simplifié**<br>`vaep` | buts | Changement des chances de marquer et d'encaisser | différence d'état avant et après chaque passe | modèle entraîné | passes du joueur, ballons touchés, profil | calculé |
| **Valeur d'action PEP**<br>`on_ball_value` | buts | Menace gagnée ou perdue, moins danger créé par la perte | xT arrivée − départ si réussie, sinon −xT départ − danger au lieu de perte | modèle entraîné | passes du joueur, ballons touchés, profil | calculé |
| **Valeur d'action par possession**<br>`offensive_contribution_per_possession` | buts | Valeur du joueur rapportée aux possessions de l'équipe | rapport | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Buts pour 90 min**<br>`goals_per_90` | buts | À partir de 45 min jouées | × 90 / minutes | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **xG pour 90 min**<br>`xg_per_90` | buts | À partir de 45 min jouées | × 90 / minutes | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **xG hors penalty pour 90 min**<br>`non_penalty_xg_per_90` | buts | À partir de 45 min jouées | × 90 / minutes | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **xA pour 90 min**<br>`xa_per_90` | buts | À partir de 45 min jouées | × 90 / minutes | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **xT créé pour 90 min**<br>`xt_added_per_90` | buts | À partir de 45 min jouées | × 90 / minutes | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **xT reçu pour 90 min**<br>`xt_received_per_90` | buts | À partir de 45 min jouées | × 90 / minutes | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Buts hors penalty pour 90 min**<br>`non_penalty_goals_per_90` | buts | Buts hors penalty × 90 / minutes | × 90 / minutes, à partir de 45 min | données événementielles | passes du joueur, ballons touchés, profil | calculé |
| **Minutes jouées (Minutes jouées)**<br>`minutes_jouees` | min | Lu à travers « Minutes jouées » : Temps de jeu inscrit dans match.json, clé « minutes » | comptage | données événementielles | passes du joueur, ballons touchés, profil | couvert : `minutes_played` |
| **Temps avant l'action (Tempo Management)**<br>`tempo_management` | s | Lu à travers « Temps avant l'action » : Même intervalle | médiane | données événementielles | passes du joueur, ballons touchés, profil | couvert : `decision_time` |
| **Réussite au-dessus de l'attendu (Distribution Quality)**<br>`distribution_quality` | points | Lu à travers « Réussite au-dessus de l'attendu » : Écart entre réussite réelle et attendue | réelle − attendue, avec la marge due au hasard | modèle entraîné | passes du joueur, ballons touchés, profil | couvert : `pass_completion_above_expected` |
| **Réussite des dribbles (Offensive One-v-One)**<br>`offensive_one_v_one` | % | Lu à travers « Réussite des dribbles » : Part réussie | rapport | données événementielles | passes du joueur, ballons touchés, profil | couvert : `dribble_success` |
| **Danger de ses pertes (Danger potentiel après la perte)**<br>`danger_potentiel_apres_la_perte` | buts | Lu à travers « Danger de ses pertes » : Buts attendus adverses après ses passes ratées selon le lieu | somme de la grille de danger | données événementielles | passes du joueur, ballons touchés, profil | couvert : `dangerous_turnovers` |
| **Danger de ses pertes (Risque spatial)**<br>`risque_spatial` | buts | Lu à travers « Danger de ses pertes » : Buts attendus adverses après ses passes ratées selon le lieu | somme de la grille de danger | données événementielles | passes du joueur, ballons touchés, profil | couvert : `dangerous_turnovers` |
| **Passes (Nombre de passes)**<br>`nombre_de_passes` | nombre | Lu à travers « Passes » : Passes tentées | comptage | données événementielles | passes du joueur, ballons touchés, profil | couvert : `total_passes` |
| **Ballons touchés (Nombre de touches)**<br>`nombre_de_touches` | nombre | Lu à travers « Ballons touchés » : Actions codées et réceptions | comptage | données événementielles | passes du joueur, ballons touchés, profil | couvert : `touches` |

**Intérêt** : voir ce que le joueur apporte avec le ballon, dans son rôle  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : numéro lisible ou confirmé ; 10 cas pour un pourcentage  
**Limites** : dépend du rôle, des partenaires et de l'adversaire ; ne jamais classer deux joueurs de rôles différents  
**Responsable** : `analyste-individuel`, utilisé par analyste-donnees, analyste-tactique, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Contrôles manqués**<br>`miscontrols` | nombre | Contrôle qui fait perdre le ballon | comptage à la main | annotation vidéo | passes du joueur, ballons touchés, profil | annotation |
| **Qualité du premier contact**<br>`first_touch_quality` | % | Premier contact qui garde le ballon jouable vers l'intention de jeu | comptage à la main | annotation vidéo | passes du joueur, ballons touchés, profil | annotation |
| **Remises**<br>`lay_off_passes` | nombre | Passe en une ou deux touches vers un partenaire qui arrive de face | comptage à la main | annotation vidéo | passes du joueur, ballons touchés, profil | annotation |

## Joueur · sans ballon

**Intérêt** : voir ce que le joueur apporte quand il n'a pas le ballon  
**Données** : positions des joueurs (suivi vidéo ou export), au moins 8 joueurs de champ visibles par équipe, possessions et ballon reconstruit  
**Valide si** : 20 s de présence en possession au moins  
**Limites** : décrit une place ou une course, jamais une intention ; l'effet sur l'adversaire est une hypothèse  
**Responsable** : `analyste-individuel`, utilisé par analyste-donnees, analyste-tactique, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Ballons reçus**<br>`offers_received` | nombre | Passes reçues | comptage | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Menace des ballons reçus**<br>`xt_received` | buts | Valeur des zones où il reçoit | somme des xT | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Réceptions en zone 14**<br>`zone_14_receptions` | nombre | Comptage | comptage | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Réceptions en demi-espace**<br>`half_space_receptions` | nombre | Comptage | comptage | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Réceptions entre les lignes**<br>`between_lines_receptions` | nombre | Entre première et dernière ligne adverses | lignes détectées à l'instant de la passe | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Réceptions près du but**<br>`deep_receptions` | nombre | À 20 m du but au plus | comptage | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Réceptions sous pression**<br>`pressured_receptions` | nombre | Adversaire à 3 m au plus à la réception | comptage | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Sorties de pression du joueur**<br>`pressure_escape_rate` | % | Action réussie après une réception sous pression | rapport | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Présence entre les lignes**<br>`between_lines_availability` | % | Temps passé entre première et dernière ligne adverses, ballon à nous | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Temps disponible**<br>`time_spent_available` | % | Temps où une passe vers lui réussirait à 70 % ou plus | modèle xPass avec positions, 35 m au plus | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Ligne de passe ouverte**<br>`passing_lane_availability` | % | Temps où aucun adversaire ne coupe la ligne ballon-joueur | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Espace autour de lui**<br>`receiving_space_quality` | m | Adversaire le plus proche, ballon à nous | moyenne | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Distance de soutien**<br>`support_distance` | m | Distance au ballon, ballon à nous | moyenne | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Angle de soutien**<br>`support_angle` | ° | Position par rapport au ballon | 0° devant, 90° à côté, 180° derrière | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Apport de largeur**<br>`width_contribution` | % | Temps comme joueur le plus écarté | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Apport de profondeur**<br>`depth_contribution` | % | Temps comme joueur le plus haut | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Part à l'équilibre préventif**<br>`rest_defence_contribution` | % | Temps derrière le ballon quand il est dans le camp adverse | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Temps devant le ballon adverse**<br>`rest_attack_contribution` | % | Temps devant le ballon, ballon à l'adversaire | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Couloirs occupés**<br>`zone_occupation` | % | Part du temps dans chacun des cinq couloirs | comptage | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Écart à sa place habituelle**<br>`position_deviation` | m | Distance entre sa place et sa place moyenne dans l'équipe, même phase | moyenne | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Temps hors de sa zone**<br>`zone_departure` | % | Temps à plus de 10 m de sa place habituelle | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Adversaires proches sans ballon**<br>`opponent_fixation` | adversaires | Adversaires à 5 m au plus | moyenne | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Temps sur la dernière ligne**<br>`defensive_line_pinning` | % | Temps à 3 m au plus de la dernière ligne adverse | part des instants | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses vers le but**<br>`vertical_runs` | nombre | Course à moins de 30° de l'axe du but | 14,4 km/h pendant 1 s, sans ballon | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses diagonales**<br>`diagonal_runs` | nombre | Entre 30 et 65° | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses latérales**<br>`horizontal_runs` | nombre | Entre 65 et 115° | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Décrochages**<br>`checking_runs` | nombre | Au-delà de 115° | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses dans le dos**<br>`runs_in_behind` | nombre | Départ devant et arrivée derrière la dernière ligne | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Dédoublements extérieurs**<br>`overlapping_runs` | nombre | Dépasse le porteur par l'extérieur | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Dédoublements intérieurs**<br>`underlapping_runs` | nombre | Dépasse le porteur par l'intérieur | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses vers le ballon**<br>`support_runs` | nombre | Réduit la distance au ballon de 5 m ou plus | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses vers la surface**<br>`box_runs` | nombre | Arrivée dans la surface | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Courses vers un demi-espace**<br>`half_space_runs` | nombre | Arrivée dans un demi-espace | même détection | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Déplacement avant de recevoir**<br>`movement_before_reception` | m | Mètres dans les 2 s avant la réception | moyenne | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Déplacement après la passe**<br>`movement_after_pass` | m | Mètres dans les 3 s après sa passe | moyenne | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Valeur sans ballon**<br>`off_ball_value` | points | Changement du contrôle utile dû à son déplacement | contrôle observé − contrôle s'il était resté sur place, toutes les 2 s | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Espace créé, total**<br>`space_creation` | points | Somme des gains de contrôle dus à ses déplacements | somme des valeurs positives | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Bonne solution non jouée**<br>`unused_passing_options` | nombre | Fois où il était la meilleure option du modèle sans recevoir | comparaison des options | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Espace créé pour les partenaires**<br>`space_created_for_teammates` | points | Changement du contrôle utile des partenaires quand il se déplace | contrôle des partenaires observé − contrôle s'il était resté sur place | tracking | courses par type, présence entre les lignes, rejeu | calculé |
| **Espace autour de lui (Free Space)**<br>`free_space` | m | Lu à travers « Espace autour de lui » : Adversaire le plus proche, ballon à nous | moyenne | tracking | courses par type, présence entre les lignes, rejeu | couvert : `receiving_space_quality` |
| **Temps disponible (Offers to Receive)**<br>`offers_to_receive` | % | Lu à travers « Temps disponible » : Temps où une passe vers lui réussirait à 70 % ou plus | modèle xPass avec positions, 35 m au plus | tracking | courses par type, présence entre les lignes, rejeu | couvert : `time_spent_available` |
| **Temps disponible (Availability Under Pressure)**<br>`availability_under_pressure` | % | Lu à travers « Temps disponible » : Temps où une passe vers lui réussirait à 70 % ou plus | modèle xPass avec positions, 35 m au plus | tracking | courses par type, présence entre les lignes, rejeu | couvert : `time_spent_available` |
| **Courses dans le dos (Deep Runs)**<br>`deep_runs` | nombre | Lu à travers « Courses dans le dos » : Départ devant et arrivée derrière la dernière ligne | même détection | tracking | courses par type, présence entre les lignes, rejeu | couvert : `runs_in_behind` |
| **Valeur sans ballon (Off-Ball xT)**<br>`off_ball_xt` | points | Lu à travers « Valeur sans ballon » : Changement du contrôle utile dû à son déplacement | contrôle observé − contrôle s'il était resté sur place, toutes les 2 s | tracking | courses par type, présence entre les lignes, rejeu | couvert : `off_ball_value` |
| **Espace créé, total (Dangerous Space Created)**<br>`dangerous_space_created` | points | Lu à travers « Espace créé, total » : Somme des gains de contrôle dus à ses déplacements | somme des valeurs positives | tracking | courses par type, présence entre les lignes, rejeu | couvert : `space_creation` |
| **Écart à sa place habituelle (Positional Discipline)**<br>`positional_discipline` | m | Lu à travers « Écart à sa place habituelle » : Distance entre sa place et sa place moyenne dans l'équipe, même phase | moyenne | tracking | courses par type, présence entre les lignes, rejeu | couvert : `position_deviation` |
| **Part à l'équilibre préventif (Team Balance Contribution)**<br>`team_balance_contribution` | % | Lu à travers « Part à l'équilibre préventif » : Temps derrière le ballon quand il est dans le camp adverse | part des instants | tracking | courses par type, présence entre les lignes, rejeu | couvert : `rest_defence_contribution` |
| **Espace créé, total (Offensive Space Creation)**<br>`offensive_space_creation` | points | Lu à travers « Espace créé, total » : Somme des gains de contrôle dus à ses déplacements | somme des valeurs positives | tracking | courses par type, présence entre les lignes, rejeu | couvert : `space_creation` |
| **Courses vers le ballon (Support Run)**<br>`support_run` | nombre | Lu à travers « Courses vers le ballon » : Réduit la distance au ballon de 5 m ou plus | même détection | tracking | courses par type, présence entre les lignes, rejeu | couvert : `support_runs` |
| **Temps disponible (Build-Up Availability)**<br>`build_up_availability` | % | Lu à travers « Temps disponible » : Temps où une passe vers lui réussirait à 70 % ou plus | modèle xPass avec positions, 35 m au plus | tracking | courses par type, présence entre les lignes, rejeu | couvert : `time_spent_available` |
| **Adversaires proches sans ballon (Defender Fixation)**<br>`defender_fixation` | adversaires | Lu à travers « Adversaires proches sans ballon » : Adversaires à 5 m au plus | moyenne | tracking | courses par type, présence entre les lignes, rejeu | couvert : `opponent_fixation` |
| **Écart à sa place habituelle (Spatial Deviation)**<br>`spatial_deviation` | m | Lu à travers « Écart à sa place habituelle » : Distance entre sa place et sa place moyenne dans l'équipe, même phase | moyenne | tracking | courses par type, présence entre les lignes, rejeu | couvert : `position_deviation` |
| **Écart à sa place habituelle (Role Compliance)**<br>`role_compliance` | m | Lu à travers « Écart à sa place habituelle » : Distance entre sa place et sa place moyenne dans l'équipe, même phase | moyenne | tracking | courses par type, présence entre les lignes, rejeu | couvert : `position_deviation` |
| **Ballons reçus (Nombre de réceptions)**<br>`nombre_de_receptions` | nombre | Lu à travers « Ballons reçus » : Passes reçues | comptage | tracking | courses par type, présence entre les lignes, rejeu | couvert : `offers_received` |
| **Menace des ballons reçus (xT reçu)**<br>`xt_recu` | buts | Lu à travers « Menace des ballons reçus » : Valeur des zones où il reçoit | somme des xT | tracking | courses par type, présence entre les lignes, rejeu | couvert : `xt_received` |

**Intérêt** : voir ce que le joueur apporte quand il n'a pas le ballon  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : 20 s de présence en possession au moins  
**Limites** : décrit une place ou une course, jamais une intention ; l'effet sur l'adversaire est une hypothèse  
**Responsable** : `analyste-individuel`, utilisé par analyste-donnees, analyste-tactique, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Appels non servis**<br>`offers_not_received` | nombre | Appels visibles sans passe ; un appel se juge à l'image, pas sur une position | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Moment du soutien**<br>`support_timing` | % | Soutien arrivé avant que le porteur en ait besoin | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Courses dans le dos du regard**<br>`blind_side_runs` | nombre | Départ hors du champ de vision du défenseur | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Contre-appels**<br>`counter_movements` | nombre | Démarrage dans un sens puis dans l'autre | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Courses de troisième homme**<br>`third_man_runs` | nombre | Course lancée pendant la passe vers un autre partenaire | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Ligne de passe ouverte par un appel**<br>`passing_lane_created` | nombre | Le déplacement d'un joueur libère une ligne pour un autre | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Supériorité numérique créée**<br>`numerical_superiority_created` | nombre | Un déplacement crée un surnombre près du ballon | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Supériorité positionnelle créée**<br>`positional_superiority_created` | nombre | Un déplacement libère un joueur entre les lignes | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Structure adverse déformée**<br>`defensive_structure_disruption` | nombre | Un déplacement sort un défenseur de sa ligne | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Adaptation du placement**<br>`positional_adaptability` | texte | Changement de place cohérent avec la situation | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Permutations**<br>`positional_rotation` | nombre | Deux joueurs échangent leur place pendant une possession | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |
| **Conservation dos au but**<br>`hold_up_play` | % | Ballons gardés dos au but avec un adversaire au contact | comptage à la main | annotation vidéo | courses par type, présence entre les lignes, rejeu | annotation |

## Joueur · décision

**Intérêt** : comparer le choix aux autres solutions, sans le confondre avec le résultat  
**Données** : passe localisée, au moins 7 partenaires et 8 adversaires visibles  
**Valide si** : 3 passes au moins par joueur, 10 par équipe  
**Limites** : le modèle ignore la consigne, l'orientation, le regard et le niveau du joueur : un regret élevé ouvre une question, il ne donne pas une faute  
**Responsable** : `analyste-individuel`, utilisé par analyste-tactique, analyste-donnees, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Solutions disponibles**<br>`available_options` | joueurs | Partenaires atteignables à 70 % ou plus au moment de la passe | modèle xPass avec positions | modèle entraîné | options au moment de la passe, regret | calculé |
| **Solutions vers l'avant**<br>`forward_options` | joueurs | Parmi elles, à plus de 2 m devant | comptage | modèle entraîné | options au moment de la passe, regret | calculé |
| **Solutions vers l'arrière**<br>`backward_options` | joueurs | Parmi elles, à plus de 2 m derrière | comptage | modèle entraîné | options au moment de la passe, regret | calculé |
| **Solutions latérales**<br>`lateral_options` | joueurs | Parmi elles, entre −2 et +2 m | comptage | modèle entraîné | options au moment de la passe, regret | calculé |
| **Valeur du choix**<br>`chosen_option_value` | buts | Valeur attendue de la passe jouée | p × gain − (1 − p) × (menace perdue + danger) | modèle entraîné | options au moment de la passe, regret | calculé |
| **Valeur de la meilleure solution**<br>`best_option_value` | buts | Valeur attendue la plus haute parmi les partenaires visibles | maximum | modèle entraîné | options au moment de la passe, regret | calculé |
| **Regret**<br>`decision_regret` | buts | Écart entre la meilleure solution et le choix | meilleure − choisie | modèle entraîné | options au moment de la passe, regret | calculé |
| **Régularité du choix**<br>`decision_consistency` | buts | Dispersion du regret | écart-type | modèle entraîné | options au moment de la passe, regret | calculé |
| **Regret sous pression**<br>`decision_under_pressure` | buts | Regret quand un adversaire est à 3 m au plus | moyenne | modèle entraîné | options au moment de la passe, regret | calculé |
| **Joue vers l'avant quand c'est possible**<br>`forward_option_recognition_proxy` | % | Passes vers l'avant quand une solution existe devant | rapport | modèle entraîné | options au moment de la passe, regret | calculé |
| **Trouve un joueur libre**<br>`free_player_identification` | % | Passes vers un partenaire à 5 m ou plus de tout adversaire | rapport | modèle entraîné | options au moment de la passe, regret | calculé |
| **Gain sur risque**<br>`risk_reward_ratio` | indice | Menace gagnée attendue sur danger attendu | rapport des sommes | modèle entraîné | options au moment de la passe, regret | calculé |
| **Risque de perte**<br>`expected_turnover_risk` | % | Probabilité moyenne de perdre la passe choisie | moyenne de 1 − xPass | modèle entraîné | options au moment de la passe, regret | calculé |
| **Conservation attendue**<br>`expected_possession_retention` | % | Probabilité d'avoir encore le ballon 5 s plus tard | modèle logistique « conservation » | modèle entraîné | options au moment de la passe, regret | calculé |
| **Valeur d'un tir à la place de la passe**<br>`shot_option_quality` | buts | xG depuis le lieu de chaque passe | moyenne | modèle entraîné | options au moment de la passe, regret | calculé |
| **Valeur d'une conduite**<br>`carry_option_quality` | buts | Valeur attendue d'une conduite vers l'espace libre devant | à programmer | modèle entraîné | options au moment de la passe, regret | à développer |
| **Risque sous pression**<br>`risque_sous_pression` | % | Risque de perte séparé selon la pression | à programmer | modèle entraîné | options au moment de la passe, regret | à développer |
| **Risque par type d'action**<br>`risque_selon_le_type_d_action` | % | Risque séparé entre passe, conduite et dribble | à programmer | modèle entraîné | options au moment de la passe, regret | à développer |
| **Risque par phase**<br>`risque_selon_la_phase_de_jeu` | % | Risque séparé par phase de jeu | à programmer | modèle entraîné | options au moment de la passe, regret | à développer |
| **Trouve un joueur libre (Spatial Awareness)**<br>`spatial_awareness` | % | Lu à travers « Trouve un joueur libre » : Passes vers un partenaire à 5 m ou plus de tout adversaire | rapport | modèle entraîné | options au moment de la passe, regret | couvert : `free_player_identification` |
| **Solutions disponibles (Available Passing Lanes)**<br>`available_passing_lanes` | joueurs | Lu à travers « Solutions disponibles » : Partenaires atteignables à 70 % ou plus au moment de la passe | modèle xPass avec positions | modèle entraîné | options au moment de la passe, regret | couvert : `available_options` |
| **Valeur du choix (Passing Option Quality)**<br>`passing_option_quality` | buts | Lu à travers « Valeur du choix » : Valeur attendue de la passe jouée | p × gain − (1 − p) × (menace perdue + danger) | modèle entraîné | options au moment de la passe, regret | couvert : `chosen_option_value` |
| **Valeur du choix (Expected Action Value)**<br>`expected_action_value` | buts | Lu à travers « Valeur du choix » : Valeur attendue de la passe jouée | p × gain − (1 − p) × (menace perdue + danger) | modèle entraîné | options au moment de la passe, regret | couvert : `chosen_option_value` |
| **Regret sous pression (Decision-Making Under Pressure)**<br>`decision_making_under_pressure` | buts | Lu à travers « Regret sous pression » : Regret quand un adversaire est à 3 m au plus | moyenne | modèle entraîné | options au moment de la passe, regret | couvert : `decision_under_pressure` |
| **Regret (Decision Quality)**<br>`decision_quality` | buts | Lu à travers « Regret » : Écart entre la meilleure solution et le choix | meilleure − choisie | modèle entraîné | options au moment de la passe, regret | couvert : `decision_regret` |
| **Risque de perte (Probabilité de perdre le ballon)**<br>`probabilite_de_perdre_le_ballon` | % | Lu à travers « Risque de perte » : Probabilité moyenne de perdre la passe choisie | moyenne de 1 − xPass | modèle entraîné | options au moment de la passe, regret | couvert : `expected_turnover_risk` |
| **Risque de perte (Risque individuel)**<br>`risque_individuel` | % | Lu à travers « Risque de perte » : Probabilité moyenne de perdre la passe choisie | moyenne de 1 − xPass | modèle entraîné | options au moment de la passe, regret | couvert : `expected_turnover_risk` |

**Intérêt** : comparer le choix aux autres solutions, sans le confondre avec le résultat  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : 3 passes au moins par joueur, 10 par équipe  
**Limites** : le modèle ignore la consigne, l'orientation, le regard et le niveau du joueur : un regret élevé ouvre une question, il ne donne pas une faute  
**Responsable** : `analyste-individuel`, utilisé par analyste-tactique, analyste-donnees, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Adaptation des choix**<br>`decision_adaptability` | texte | Changement de choix quand la situation se répète | comptage à la main | annotation vidéo | options au moment de la passe, regret | annotation |

## Joueur · gardien

**Intérêt** : décrire le jeu du gardien, avec et sans ballon  
**Données** : arrêts codés, gardien suivi (clé « gardiens »), placement du tir dans le but  
**Valide si** : gardien visible ; le plan large le perd souvent  
**Limites** : peu de tirs par match ; aucun jugement sur un match  
**Responsable** : `analyste-individuel`, utilisé par analyste-video, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Arrêts**<br>`saves` | nombre | Arrêts codés | comptage | annotation vidéo | rejeu, carte des tirs subis | calculé |
| **Arrêts sur tirs cadrés**<br>`save_percentage` | % | Arrêts / tirs cadrés subis | arrêts / tirs cadrés subis | annotation vidéo | rejeu, carte des tirs subis | calculé |
| **xG après tir subis**<br>`post_shot_xg_against` | buts | Somme de l'xG après tir des tirs cadrés subis | somme du modèle « après tir » | annotation vidéo | rejeu, carte des tirs subis | calculé |
| **Buts évités**<br>`post_shot_xg_minus_goals_conceded` | buts | xG après tir subis − buts encaissés | xG après tir subis − buts | annotation vidéo | rejeu, carte des tirs subis | calculé |
| **Efficacité sur tir**<br>`shot_stopping_efficiency` | buts/tir | Buts évités par tir cadré | buts évités / tirs cadrés | annotation vidéo | rejeu, carte des tirs subis | calculé |

**Intérêt** : décrire le jeu du gardien, avec et sans ballon  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : gardien visible ; le plan large le perd souvent  
**Limites** : peu de tirs par match ; aucun jugement sur un match  
**Responsable** : `analyste-individuel`, utilisé par analyste-video, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Placement avant le tir**<br>`positioning_before_shot` | texte | Sur l'axe ballon-but, avancé ou en retrait | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |
| **But couvert**<br>`goal_coverage` | % | Part du cadre couverte ; demande l'angle du but | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |
| **Centres captés**<br>`crosses_claimed` | nombre | Centres captés ou boxés | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |
| **Centres interceptés**<br>`cross_interception_rate` | % | Captés ou boxés sur centres jouables | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |
| **Sorties**<br>`sweeping_actions` | nombre | Interventions dans le dos de la défense | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |
| **Actions hors surface**<br>`actions_outside_penalty_area` | nombre | Ballons joués hors de la surface | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |
| **Couverture de la profondeur**<br>`depth_coverage` | m | Distance moyenne entre gardien et dernière ligne | comptage à la main | annotation vidéo | rejeu, carte des tirs subis | annotation |

## Joueur · prises d'information

**Intérêt** : voir ce que le joueur regarde avant de jouer  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : tête et épaules visibles ; sinon « non jugeable »  
**Limites** : impossible sur la plupart des plans larges ; ne pas remplacer par une supposition  
**Responsable** : `analyste-video`, utilisé par analyste-individuel, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Orientation à la réception**<br>`receiving_orientation` | texte | Corps ouvert ou fermé, vu à l'image | comptage à la main | annotation vidéo | comptage par réception | annotation |
| **Orientation du corps**<br>`body_orientation` | texte | Ouverte ou fermée ; souvent non jugeable en plan large | comptage à la main | annotation vidéo | comptage par réception | annotation |
| **Fréquence des prises d'information**<br>`scanning_frequency` | par min | Mouvements de tête comptés à la main, plan serré indispensable | comptage à la main | annotation vidéo | comptage par réception | annotation |
| **Direction du premier contact**<br>`first_touch_direction` | texte | Vers l'avant, le côté ou l'arrière | comptage à la main | annotation vidéo | comptage par réception | annotation |
| **Avantage du premier contact**<br>`first_touch_advantage` | % | Premier contact qui élimine ou écarte un adversaire | comptage à la main | annotation vidéo | comptage par réception | annotation |

**Intérêt** : voir ce que le joueur regarde avant de jouer  
**Données** : annotation image par image sur plan serré  
**Valide si** : tête et épaules visibles ; sinon « non jugeable »  
**Limites** : impossible sur la plupart des plans larges ; ne pas remplacer par une supposition  
**Responsable** : `analyste-video`, utilisé par analyste-individuel, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Regards avant réception**<br>`scanning_before_reception` | nombre | Regards dans les 10 s avant de recevoir ; qualificatif « scans_avant » | moyenne ou part des réceptions annotées | annotation vidéo | comptage par réception | calculé |
| **Regards après réception**<br>`scanning_after_reception` | nombre | Regards entre la réception et l'action ; qualificatif « scans_apres » | moyenne ou part des réceptions annotées | annotation vidéo | comptage par réception | calculé |
| **Réceptions corps ouvert**<br>`open_body_reception` | % | Qualificatif « orientation » = ouverte | moyenne ou part des réceptions annotées | annotation vidéo | comptage par réception | calculé |
| **Réceptions corps fermé**<br>`closed_body_reception` | % | Qualificatif « orientation » = fermée | moyenne ou part des réceptions annotées | annotation vidéo | comptage par réception | calculé |

**Intérêt** : voir ce que le joueur regarde avant de jouer  
**Données** : orientation de la tête, image serrée ou capteur  
**Valide si** : tête et épaules visibles ; sinon « non jugeable »  
**Limites** : impossible sur la plupart des plans larges ; ne pas remplacer par une supposition  
**Responsable** : `analyste-video`, utilisé par analyste-individuel, coach-adjoint

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Champ de vision**<br>`visual_field_estimation` | texte | Zone vue par le joueur | impossible aujourd'hui | indisponible | comptage par réception | donnée absente |

## Modèles et science des données

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : relevé à la main dans la vidéo, avec les séquences vues  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Réussite d'un circuit**<br>`pattern_success_rate` | % | Part des répétitions d'un circuit qui atteignent leur but | comptage à la main | annotation vidéo | explorateur | annotation |
| **Écart de moment**<br>`timing_deviation` | s | Retard ou avance d'un déplacement sur la référence de l'entraîneur | comptage à la main | annotation vidéo | explorateur | annotation |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : aucune donnée nouvelle : comparer la place réelle à la place de couverture calculée, à programmer après contrôle du suivi  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Écart de couverture**<br>`defensive_coverage_difference` | points | Couverture réelle moins couverture à la place de référence | à programmer | modèle entraîné | explorateur | à développer |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : aucune donnée nouvelle : écart entre contrôle réel et contrôle du joueur moyen à la même place, à programmer  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Écart de contrôle**<br>`pitch_control_difference` | points | Contrôle réel moins contrôle à la place de référence | à programmer | modèle entraîné | explorateur | à développer |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : xG de tous nos matchs, dans la boucle ; la formule par match existe  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Points attendus sur la saison**<br>`season_xpts` | points | Somme des points attendus par match, dans la mémoire longue | à programmer | modèle entraîné | explorateur | à développer |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : xG et résultat de tous nos matchs  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Points réels moins attendus**<br>`actual_points_minus_xpts` | points | Différence sur la saison | à programmer | modèle entraîné | explorateur | à développer |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : assez de tirs après un même circuit : plusieurs matchs codés  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **xG d'un circuit**<br>`pattern_xg` | buts | xG des possessions qui contiennent un circuit répété | à programmer | modèle entraîné | explorateur | à développer |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : plusieurs matchs codés avec les mêmes joueurs  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Évolution d'un circuit**<br>`pattern_evolution` | texte | Fréquence d'un circuit entre plusieurs matchs | à programmer | modèle entraîné | explorateur | à développer |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : suivi du ballon à l'image  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Vitesse du ballon**<br>`vitesse_du_ballon` | m/s | Vitesse réelle du ballon | impossible aujourd'hui | indisponible | explorateur | donnée absente |

**Intérêt** : relier les données aux mécanismes de jeu  
**Données** : xG de tous les matchs du championnat  
**Valide si** : voir FOOTBALL_DATA_MODELS.md  
**Limites** : aucun modèle n'a été appris à notre niveau  
**Responsable** : `analyste-donnees`, utilisé par analyste-tactique, controleur

| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |
|---|---|---|---|---|---|---|
| **Classement attendu**<br>`expected_league_table` | tableau | Points attendus de toutes les équipes | impossible aujourd'hui | indisponible | explorateur | donnée absente |

| Élément | Type | Où et comment | Statut |
|---|---|---|---|
| Sequence Models | méthode | Anticiper les déplacements à partir d'une suite de positions | modèle à entraîner |
| LSTM | méthode | Réseau de neurones pour séquences | modèle à entraîner |
| Transformers | méthode | Réseau de neurones pour séquences | modèle à entraîner |
| Graph Neural Networks | méthode | Relations entre joueurs apprises | modèle à entraîner |
| Imitation Learning | méthode | Position qu'aurait prise une équipe de référence | modèle à entraîner |
| Gaussian Mixture Models | méthode | Regroupement probabiliste | modèle à entraîner |
| DBSCAN | méthode | Regroupement par densité | modèle à entraîner |
| HDBSCAN | méthode | Regroupement par densité hiérarchique | modèle à entraîner |
| Hierarchical Clustering | méthode | Arbre de ressemblances | modèle à entraîner |
| Hidden Markov Models | méthode | Succession d'états de jeu | modèle à entraîner |
| Dynamic Time Warping | méthode | Comparer deux séquences de durées différentes | modèle à entraîner |
| Dimensionality Reduction | méthode | Résumer beaucoup de mesures | modèle à entraîner |
| PCA | méthode | Axes principaux des profils | modèle à entraîner |
| UMAP | méthode | Projection en deux dimensions | modèle à entraîner |
| Random Forest | méthode | Autre algorithme pour l'xG | modèle à entraîner |
| Gradient Boosting | méthode | Autre algorithme pour l'xG | modèle à entraîner |
| XGBoost | méthode | Autre algorithme pour l'xG | modèle à entraîner |
| LightGBM | méthode | Autre algorithme pour l'xG | modèle à entraîner |
| Sequence Clustering | méthode | Familles de possessions | modèle à entraîner |
| Graph Clustering | méthode | Familles de réseaux de passes | modèle à entraîner |
| Tactical Pattern Library | méthode | Circuits types retrouvés d'un match à l'autre | modèle à entraîner |
| Formation Clusters | méthode | Structures types de l'équipe | modèle à entraîner |
| Build-Up Clusters | méthode | Constructions types | modèle à entraîner |
| Pressing Clusters | méthode | Pressings types | modèle à entraîner |
| Transition Clusters | méthode | Transitions types | modèle à entraîner |
| Passing Sequence Clusters | méthode | Enchaînements types | modèle à entraîner |

## Visualisations

| Élément | Type | Où et comment | Statut |
|---|---|---|---|
| Defender Displacement Map | visualisation | Défenseurs sortis de leur zone, tracés à la demande avec /habillage | annotation |
| Cover Shadow Map | visualisation | Lignes fermées derrière un presseur, tracées à la demande avec /habillage | annotation |
| Set-Piece Movement Map | visualisation | Trajets de la frappe au premier contact ; le rejeu les montre déjà en mouvement | à développer |
| Set-Piece Final Positions | visualisation | Image figée au premier contact ; accessible dans le rejeu en avançant le temps | à développer |
| Routine Comparison | visualisation | Superposition de plusieurs coups de pied | à développer |
| Percentile Radar | visualisation | Place du joueur parmi des joueurs comparables | donnée absente |
| Player Similarity Map | visualisation | Joueurs placés selon leur ressemblance | modèle à entraîner |
| Terrain 2D interactif | visualisation | Explorateur, vue « Rejeu 2D interactif » (famille Collectif) | calculé |
| Position moyenne des joueurs | visualisation | Explorateur, vue « Positions moyennes » (famille Collectif) | calculé |
| Position moyenne par phase de jeu | visualisation | Explorateur, vue « Positions moyennes : avec et sans ballon » (famille Collectif) | calculé |
| Heatmaps collectives | visualisation | Explorateur, vue « Carte de chaleur collective » (famille Collectif) | calculé |
| Convex Hull | visualisation | Explorateur, vue « Enveloppe de l'équipe » (famille Collectif) | calculé |
| Voronoi Diagram | visualisation | Explorateur, vue « Voronoï » (famille Collectif) | calculé |
| Pitch Control Map | visualisation | Explorateur, vue « Contrôle du terrain, image par image » (famille Collectif) | calculé |
| Dynamic Formation Map | visualisation | Explorateur, vue « Lignes et structure dynamiques » (famille Collectif) | calculé |
| Spatial Dominance Map | visualisation | Explorateur, vue « Domination de l'espace, moyenne » (famille Collectif) | calculé |
| Free Space Map | visualisation | Explorateur, vue « Espaces libres, moyenne (loin de tout adversaire) » (famille Collectif) | calculé |
| Numerical Superiority Map | visualisation | Explorateur, vue « Supériorité numérique par zone » (famille Collectif) | calculé |
| Team Centroid Evolution | visualisation | Explorateur, vue « Centre de l'équipe (m) » (famille Collectif) | calculé |
| Defensive Line Evolution | visualisation | Explorateur, vue « Hauteur de la dernière ligne (m) » (famille Collectif) | calculé |
| Interline Distance Evolution | visualisation | Explorateur, vue « Distance entre les lignes (m) » (famille Collectif) | calculé |
| Team Width Evolution | visualisation | Explorateur, vue « Largeur (m) » (famille Collectif) | calculé |
| Team Length Evolution | visualisation | Explorateur, vue « Profondeur (m) » (famille Collectif) | calculé |
| Formation Evolution Timeline | visualisation | Explorateur, vue « Structure lue au fil du temps » (famille Collectif) | calculé |
| Pass Map | visualisation | Explorateur, vue « Carte des passes » (famille Possession) | calculé |
| Progressive Pass Map | visualisation | Explorateur, vue « Passes progressives » (famille Possession) | calculé |
| Progressive Carry Map | visualisation | Explorateur, vue « Conduites progressives » (famille Possession) | calculé |
| Line-Breaking Pass Map | visualisation | Explorateur, vue « Passes qui cassent une ligne » (famille Possession) | calculé |
| Packing Map | visualisation | Explorateur, vue « Adversaires éliminés par passe » (famille Possession) | calculé |
| Possession Flow Map | visualisation | Explorateur, vue « Flux du ballon entre zones » (famille Possession) | calculé |
| Passing Direction Map | visualisation | Explorateur, vue « Direction des passes » (famille Possession) | calculé |
| Build-Up Pattern Map | visualisation | Explorateur, vue « Construction depuis le premier tiers » (famille Possession) | calculé |
| Final Third Entry Map | visualisation | Explorateur, vue « Entrées dans le dernier tiers » (famille Possession) | calculé |
| Box Entry Map | visualisation | Explorateur, vue « Entrées dans la surface » (famille Possession) | calculé |
| xT Heatmap | visualisation | Explorateur, vue « Menace gagnée par zone de départ » (famille Possession) | calculé |
| xT Flow Map | visualisation | Explorateur, vue « Passes qui créent de la menace » (famille Possession) | calculé |
| Possession Sequence Timeline | visualisation | Explorateur, vue « Possessions au fil du temps » (famille Possession) | calculé |
| Zone-to-Zone Passing Matrix | visualisation | Explorateur, vue « Passes d'une zone à l'autre » (famille Possession) | calculé |
| Shot Map | visualisation | Explorateur, vue « Tirs » (famille Finition) | calculé |
| xG Shot Map | visualisation | Explorateur, vue « Tirs, taille selon l'xG » (famille Finition) | calculé |
| Shot Density Map | visualisation | Explorateur, vue « Densité des tirs » (famille Finition) | calculé |
| Goal Map | visualisation | Explorateur, vue « Buts » (famille Finition) | calculé |
| Assist Map | visualisation | Explorateur, vue « Passes décisives » (famille Finition) | calculé |
| Chance Creation Map | visualisation | Explorateur, vue « Dernières passes avant un tir » (famille Finition) | calculé |
| Cutback Map | visualisation | Explorateur, vue « Centres en retrait » (famille Finition) | calculé |
| Cross Map | visualisation | Explorateur, vue « Centres » (famille Finition) | calculé |
| Box Occupation Map | visualisation | Explorateur, vue « Présence dans la surface, ballon à nous » (famille Finition) | calculé |
| Attacking Sequence Map | visualisation | Explorateur, vue « Actions des possessions terminées par un tir » (famille Finition) | calculé |
| xG Timeline | visualisation | Explorateur, vue « xG au fil du temps » (famille Finition) | calculé |
| Cumulative xG Chart | visualisation | Explorateur, vue « xG cumulé » (famille Finition) | calculé |
| xG Chain Network | visualisation | Explorateur, vue « Réseau des possessions terminées par un tir » (famille Finition) | calculé |
| Pressing Heatmap | visualisation | Explorateur, vue « Zones de pression » (famille Défense) | calculé |
| Pressure Map | visualisation | Explorateur, vue « Pressions » (famille Défense) | calculé |
| High Turnover Map | visualisation | Explorateur, vue « Ballons gagnés haut » (famille Défense) | calculé |
| Recovery Map | visualisation | Explorateur, vue « Récupérations » (famille Défense) | calculé |
| Interception Map | visualisation | Explorateur, vue « Interceptions » (famille Défense) | calculé |
| Tackle Map | visualisation | Explorateur, vue « Tacles » (famille Défense) | calculé |
| Defensive Block Map | visualisation | Explorateur, vue « Bloc sans ballon » (famille Défense) | calculé |
| Rest Defence Map | visualisation | Explorateur, vue « Joueurs derrière le ballon quand on attaque » (famille Défense) | calculé |
| Defensive Vulnerability Map | visualisation | Explorateur, vue « Zones contrôlées par l'adversaire quand il a le ballon » (famille Défense) | calculé |
| Pressing Trigger Timeline | visualisation | Explorateur, vue « Pressions au fil du temps » (famille Défense) | calculé |
| PPDA Evolution Chart | visualisation | Explorateur, vue « PPDA glissant » (famille Défense) | calculé |
| Ball Recovery Map | visualisation | Explorateur, vue « Début des possessions gagnées » (famille Transitions) | calculé |
| Ball Loss Map | visualisation | Explorateur, vue « Pertes » (famille Transitions) | calculé |
| Counterattack Map | visualisation | Explorateur, vue « Actions dans les 15 s après récupération » (famille Transitions) | calculé |
| Counterpressing Map | visualisation | Explorateur, vue « Pressions dans les 5 s après perte » (famille Transitions) | calculé |
| Transition Sequence Map | visualisation | Explorateur, vue « Enchaînements après récupération » (famille Transitions) | calculé |
| Recovery Time Chart | visualisation | Explorateur, vue « Temps pour récupérer le ballon (s) » (famille Transitions) | calculé |
| Transition xG Timeline | visualisation | Explorateur, vue « xG en transition, cumulé » (famille Transitions) | calculé |
| Rest Defence at Ball Loss | visualisation | Explorateur, vue « Placement à la perte » (famille Transitions) | calculé |
| Dynamic Transition Animation | visualisation | Explorateur, vue « Rejeu des transitions » (famille Transitions) | calculé |
| Transition Vulnerability Heatmap | visualisation | Explorateur, vue « Danger des pertes selon le lieu » (famille Transitions) | calculé |
| Passing Network | visualisation | Explorateur, vue « Réseau de passes » (famille Réseau) | calculé |
| Directed Passing Network | visualisation | Explorateur, vue « Réseau orienté » (famille Réseau) | calculé |
| Weighted Passing Network | visualisation | Explorateur, vue « Réseau pondéré par le volume » (famille Réseau) | calculé |
| Progressive Passing Network | visualisation | Explorateur, vue « Réseau des passes progressives » (famille Réseau) | calculé |
| xT Passing Network | visualisation | Explorateur, vue « Réseau pondéré par la menace » (famille Réseau) | calculé |
| Passing Matrix | visualisation | Explorateur, vue « Qui donne à qui » (famille Réseau) | calculé |
| Player Connectivity Graph | visualisation | Explorateur, vue « Nombre de partenaires reliés » (famille Réseau) | calculé |
| Passing Cluster Map | visualisation | Explorateur, vue « Sous-groupes de passes » (famille Réseau) | calculé |
| Network Evolution Timeline | visualisation | Explorateur, vue « Passes réussies cumulées » (famille Réseau) | calculé |
| Speed Distribution Chart | visualisation | Explorateur, vue « Distance par zone de vitesse (m) » (famille Physique) | calculé |
| Distance by Phase of Play | visualisation | Explorateur, vue « Distance avec et sans ballon (m) » (famille Physique) | calculé |
| Team Physical Timeline | visualisation | Explorateur, vue « Distance par minute et par joueur suivi (m/min) » (famille Physique) | calculé |
| Sprint Map | visualisation | Explorateur, vue « Sprints » (famille Physique) | calculé |
| Acceleration Map | visualisation | Explorateur, vue « Accélérations » (famille Physique) | calculé |
| Deceleration Map | visualisation | Explorateur, vue « Freinages » (famille Physique) | calculé |
| High Intensity Heatmap | visualisation | Explorateur, vue « Zones de course rapide » (famille Physique) | calculé |
| Peak Demands Chart | visualisation | Explorateur, vue « Minute la plus exigeante (m/min) » (famille Physique) | calculé |
| Physical Output Comparison | visualisation | Explorateur, vue « Distance par minute (m) » (famille Physique) | calculé |
| Match Momentum Chart | visualisation | Explorateur, vue « Momentum : xT gagné moins concédé » (famille Temps) | calculé |
| Rolling xG Chart | visualisation | Explorateur, vue « xG glissant » (famille Temps) | calculé |
| Rolling xT Chart | visualisation | Explorateur, vue « xT glissant » (famille Temps) | calculé |
| Possession Evolution | visualisation | Explorateur, vue « Possession glissante (%) » (famille Temps) | calculé |
| Field Tilt Evolution | visualisation | Explorateur, vue « Field tilt glissant (%) » (famille Temps) | calculé |
| PPDA Evolution | visualisation | Explorateur, vue « PPDA glissant » (famille Temps) | calculé |
| Game State Timeline | visualisation | Explorateur, vue « État du score » (famille Temps) | calculé |
| Substitution Impact Timeline | visualisation | Explorateur, vue « xT glissant et changements » (famille Temps) | calculé |
| Corner Delivery Map | visualisation | Explorateur, vue « Corners » (famille Coups de pied arrêtés) | calculé |
| Free-Kick Delivery Map | visualisation | Explorateur, vue « Coups francs » (famille Coups de pied arrêtés) | calculé |
| First Contact Map | visualisation | Explorateur, vue « Premier contact » (famille Coups de pied arrêtés) | calculé |
| Second Ball Map | visualisation | Explorateur, vue « Second ballon » (famille Coups de pied arrêtés) | calculé |
| Set-Piece xG Map | visualisation | Explorateur, vue « Tirs sur coup de pied arrêté » (famille Coups de pied arrêtés) | calculé |
| Set-Piece Starting Positions | visualisation | Explorateur, vue « Placement au départ » (famille Coups de pied arrêtés) | calculé |
| Dynamic Set-Piece Replay | visualisation | Explorateur, vue « Rejeu des coups de pied arrêtés » (famille Coups de pied arrêtés) | calculé |
| Player Radar | visualisation | Explorateur, vue « Profil du joueur » (famille Joueur) | calculé |
| Player Heatmap | visualisation | Explorateur, vue « Carte de chaleur » (famille Joueur) | calculé |
| Touch Map | visualisation | Explorateur, vue « Ballons touchés » (famille Joueur) | calculé |
| Carry Map | visualisation | Explorateur, vue « Conduites » (famille Joueur) | calculé |
| Defensive Action Map | visualisation | Explorateur, vue « Actions défensives » (famille Joueur) | calculé |
| Run Map | visualisation | Explorateur, vue « Courses sans ballon » (famille Joueur) | calculé |
| Receiving Map | visualisation | Explorateur, vue « Ballons reçus » (famille Joueur) | calculé |
| Performance Timeline | visualisation | Explorateur, vue « Valeur d'action cumulée » (famille Joueur) | calculé |
| Player Comparison | visualisation | Explorateur, vue « Comparer sur une mesure » (famille Joueur) | calculé |
| Individual Pass Map | visualisation | Explorateur, vue « Passes » (famille Joueur) | calculé |
| xPass Map | visualisation | Explorateur, vue « Passes selon leur difficulté » (famille Joueur) | calculé |
| Dribble Map | visualisation | Explorateur, vue « Dribbles » (famille Joueur) | calculé |
| Turnover Map | visualisation | Explorateur, vue « Ballons perdus » (famille Joueur) | calculé |
| Passing Direction Radar | visualisation | Explorateur, vue « Direction des passes » (famille Joueur) | calculé |
| Pass Length Distribution | visualisation | Explorateur, vue « Longueur des passes » (famille Joueur) | calculé |
| Off-Ball Run Map | visualisation | Explorateur, vue « Courses sans ballon » (famille Sans ballon) | calculé |
| Run Classification Map | visualisation | Explorateur, vue « Courses par type » (famille Sans ballon) | calculé |
| Between-Lines Availability Map | visualisation | Explorateur, vue « Présence entre les lignes adverses » (famille Sans ballon) | calculé |
| Space Creation Map | visualisation | Explorateur, vue « Espace créé pour les partenaires (points) » (famille Sans ballon) | calculé |
| Receiving Availability Map | visualisation | Explorateur, vue « Temps disponible pour recevoir (%) » (famille Sans ballon) | calculé |
| Off-Ball xT Map | visualisation | Explorateur, vue « Valeur sans ballon (points) » (famille Sans ballon) | calculé |
| Player Pitch Control Map | visualisation | Explorateur, vue « Terrain contrôlé par joueur (%) » (famille Sans ballon) | calculé |
| Movement Sequence Animation | visualisation | Explorateur, vue « Rejeu avec traces de course » (famille Sans ballon) | calculé |
| Positional Discipline Timeline | visualisation | Explorateur, vue « Écart à la place habituelle (m) » (famille Sans ballon) | calculé |
| Decision Map | visualisation | Explorateur, vue « Options au moment de chaque passe » (famille Décision) | calculé |
| Available Options Map | visualisation | Explorateur, vue « Solutions disponibles » (famille Décision) | calculé |
| Passing Probability Map | visualisation | Explorateur, vue « Probabilité de réussite par solution » (famille Décision) | calculé |
| Passing Lane Map | visualisation | Explorateur, vue « Lignes de passe » (famille Décision) | calculé |
| Risk-Reward Map | visualisation | Explorateur, vue « Gain et risque par solution » (famille Décision) | calculé |
| Expected Action Value Map | visualisation | Explorateur, vue « Valeur attendue par solution » (famille Décision) | calculé |
| Decision Comparison | visualisation | Explorateur, vue « Regret moyen par joueur » (famille Décision) | calculé |
| Best Option vs Chosen Option | visualisation | Explorateur, vue « Choix et meilleure solution du modèle » (famille Décision) | calculé |
| Decision Regret Timeline | visualisation | Explorateur, vue « Regret au fil du temps » (famille Décision) | calculé |
| Decision Under Pressure Radar | visualisation | Explorateur, vue « Décider sous pression » (famille Décision) | calculé |
| Player Shot Map | visualisation | Explorateur, vue « Tirs du joueur » (famille Joueur) | calculé |
| Player xG Map | visualisation | Explorateur, vue « Tirs du joueur, taille selon l'xG » (famille Joueur) | calculé |
| Player xA Map | visualisation | Explorateur, vue « Passes menant à un tir » (famille Joueur) | calculé |
| Player xT Map | visualisation | Explorateur, vue « Menace créée par passe » (famille Joueur) | calculé |
| Player VAEP Map | visualisation | Explorateur, vue « Passes selon le VAEP simplifié » (famille Joueur) | calculé |
| Offensive Contribution Timeline | visualisation | Explorateur, vue « Menace créée, cumulée » (famille Joueur) | calculé |
| Offensive Contribution Radar | visualisation | Explorateur, vue « Contribution offensive » (famille Joueur) | calculé |
| Goal Contribution Network | visualisation | Explorateur, vue « Réseau des possessions terminées par un tir » (famille Joueur) | calculé |
| Counterpressure Map | visualisation | Explorateur, vue « Pressions après perte » (famille Joueur) | calculé |
| Defensive Coverage Map | visualisation | Explorateur, vue « Zone couverte sans ballon » (famille Joueur) | calculé |
| Recovery Run Map | visualisation | Explorateur, vue « Courses de repli » (famille Joueur) | calculé |
| Defensive Positioning Timeline | visualisation | Explorateur, vue « Hauteur du joueur (m) » (famille Joueur) | calculé |
| Player Speed Timeline | visualisation | Explorateur, vue « Vitesse (km/h) » (famille Joueur) | calculé |
| Tactical Run Map | visualisation | Explorateur, vue « Courses par type » (famille Joueur) | calculé |
| Physical Performance Radar | visualisation | Explorateur, vue « Profil physique » (famille Joueur) | calculé |
| Speed by Phase of Play | visualisation | Explorateur, vue « Vitesse moyenne avec et sans ballon (km/h) » (famille Joueur) | calculé |
| xT Map | visualisation | Explorateur, vue « Valeur xT de chaque zone » (famille Modèles) | calculé |
| Pitch Control Evolution | visualisation | Explorateur, vue « Part du terrain contrôlée (%) » (famille Modèles) | calculé |
| Ghosting Replay | visualisation | Explorateur, vue « Place réelle et place habituelle » (famille Modèles) | calculé |

## Fonctions transversales

| Élément | Type | Où et comment | Statut |
|---|---|---|---|
| Notre équipe | contexte | chaque mesure est calculée pour « nous » et « adverse » | intégré |
| L'équipe adverse | contexte | chaque mesure est calculée pour « nous » et « adverse » | intégré |
| Les deux équipes simultanément | contexte | chaque mesure est calculée pour « nous » et « adverse » | intégré |
| Une période spécifique | contexte | filtre de temps de l'explorateur ; extrait séparé pour les mesures | intégré |
| Une séquence vidéo | contexte | filtre de temps de l'explorateur ; extrait séparé pour les mesures | intégré |
| Périodes personnalisées | contexte | filtre de temps de l'explorateur ; extrait séparé pour les mesures | intégré |
| Une phase de jeu spécifique | contexte | mesures avec et sans ballon, tableau « contextes » de analytique.json | intégré |
| Un match complet | contexte | même outil ; dépend du temps codé et suivi | intégré |
| Plusieurs matchs | contexte | boucle.py comparer, filtres de saison et de dates | intégré |
| Une période de compétition | contexte | boucle.py comparer, filtres de saison et de dates | intégré |
| Une saison complète | contexte | boucle.py comparer, filtres de saison et de dates | intégré |
| Fenêtres glissantes de 1 minute | paramètre | règle « fenetres_minutes » ; l'outil prend la plus longue que l'extrait permet | intégré |
| Fenêtres glissantes de 3 minutes | paramètre | règle « fenetres_minutes » ; l'outil prend la plus longue que l'extrait permet | intégré |
| Fenêtres glissantes de 5 minutes | paramètre | règle « fenetres_minutes » ; l'outil prend la plus longue que l'extrait permet | intégré |
| Fenêtres glissantes de 10 minutes | paramètre | règle « fenetres_minutes » ; l'outil prend la plus longue que l'extrait permet | intégré |
| Fenêtres glissantes de 15 minutes | paramètre | règle « fenetres_minutes » ; l'outil prend la plus longue que l'extrait permet | intégré |
| Première mi-temps | contexte | périodes de match.json, filtre de temps | intégré |
| Deuxième mi-temps | contexte | périodes de match.json, filtre de temps | intégré |
| L'équipe mène | contexte | buts codés et moments.csv : mesure « Selon le score » | intégré |
| L'équipe est menée | contexte | buts codés et moments.csv : mesure « Selon le score » | intégré |
| Le score est à égalité | contexte | buts codés et moments.csv : mesure « Selon le score » | intégré |
| L'équipe joue en supériorité numérique | contexte | carton rouge inscrit dans moments.csv ; séparation des mesures à programmer | à développer |
| L'équipe joue en infériorité numérique | contexte | carton rouge inscrit dans moments.csv ; séparation des mesures à programmer | à développer |
| Un changement tactique intervient | contexte | moments.csv, comparaison 10 min avant et après | intégré |
| Un remplacement intervient | contexte | moments.csv, comparaison 10 min avant et après | intégré |
| Corners offensifs | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Corners défensifs | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Coups francs directs | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Coups francs indirects | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Penalties | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Touches offensives | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Touches défensives | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Six mètres | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Engagements | contexte | qualificatif « cpa », pour chaque équipe | intégré |
| Coups francs excentrés | contexte | lieu du coup franc, carte des coups francs | intégré |
| Coups francs axiaux | contexte | lieu du coup franc, carte des coups francs | intégré |
| Ses performances avec ballon | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Ses performances sans ballon | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Son intelligence tactique | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Sa prise de décision | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Sa contribution offensive | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Sa contribution défensive | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Sa contribution physique | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Son rôle dans le fonctionnement collectif | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Ses relations avec les partenaires | contexte | rubrique du rapport individuel (modeles/rapports/joueur-avance.md) | intégré |
| Identifiant du joueur | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Nom | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Numéro | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Équipe | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Poste nominal | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Rôle fonctionnel | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Titulaire ou remplaçant | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Périodes de présence sur le terrain | contexte | match.json (roles, minutes) et rapport individuel ; les noms restent dans prive/ | intégré |
| Technical Performance | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Tactical Performance | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Decision-Making Performance | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Offensive Contribution | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Defensive Contribution | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Physical Performance | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Spatial Intelligence | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Collective Contribution | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Overall Performance Score | méthode | roles.py profil : score pondéré, expliqué, désactivable ; refusé sans 10 joueurs comparables à 450 minutes | intégré |
| Sous pression | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Sans pression | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| En supériorité numérique | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| En infériorité numérique | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Dans le premier tiers | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Dans le deuxième tiers | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Dans le dernier tiers | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Dans les demi-espaces | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Dans la zone 14 | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| Dans la surface | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| En transition | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| En attaque placée | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| En construction basse | contexte | tableau « contextes » de analytique.json : passes, réussite réelle et attendue, xT | intégré |
| La qualité du choix | méthode | regret : choix comparé aux autres solutions | intégré |
| La qualité de l'exécution | méthode | réussite au-dessus de l'attendu | intégré |
| Le résultat de l'action | méthode | colonne « resultat », jamais confondue avec la décision | intégré |
| De la pression adverse | méthode | pris en compte dans les options de passe | intégré |
| De la position du ballon | méthode | pris en compte dans les options de passe | intégré |
| Des partenaires disponibles | méthode | pris en compte dans les options de passe | intégré |
| De la visibilité réelle des données | méthode | pris en compte dans les options de passe | intégré |
| De l'incertitude du modèle | méthode | pris en compte dans les options de passe | intégré |
| Du rôle du joueur | méthode | le modèle l'ignore : à ajouter par l'analyste dans la lecture du regret | annotation |
| Des principes de jeu | méthode | le modèle l'ignore : à ajouter par l'analyste dans la lecture du regret | annotation |
| Du score | méthode | le modèle l'ignore : à ajouter par l'analyste dans la lecture du regret | annotation |
| Du temps restant | méthode | le modèle l'ignore : à ajouter par l'analyste dans la lecture du regret | annotation |
| Des seuils de vitesse absolus | paramètre | match.json, clés « regles » et « analytique » | intégré |
| Des seuils d'accélération | paramètre | match.json, clés « regles » et « analytique » | intégré |
| Des seuils de décélération | paramètre | match.json, clés « regles » et « analytique » | intégré |
| De la durée minimale d'un sprint | paramètre | match.json, clés « regles » et « analytique » | intégré |
| Des fenêtres de récupération | paramètre | match.json, clés « regles » et « analytique » | intégré |
| Des seuils relatifs à la vitesse maximale | paramètre | demande la vitesse maximale connue de chaque joueur | donnée absente |
| De la durée minimale d'un effort | paramètre | arguments de moteur.physique et moteur.lisser | intégré |
| Des paramètres de lissage du tracking | paramètre | arguments de moteur.physique et moteur.lisser | intégré |
| Pressing | contexte | famille « pressing » du dictionnaire | intégré |

## Rôles

| Élément | Type | Où et comment | Statut |
|---|---|---|---|
| Selon la phase de jeu | contexte | un joueur peut recevoir plusieurs rôles ; roles.py profil se relance avec chacun | intégré |
| Selon le système | contexte | un joueur peut recevoir plusieurs rôles ; roles.py profil se relance avec chacun | intégré |
| Selon le contexte | contexte | un joueur peut recevoir plusieurs rôles ; roles.py profil se relance avec chacun | intégré |
| Selon la position du ballon | contexte | un joueur peut recevoir plusieurs rôles ; roles.py profil se relance avec chacun | intégré |
| Selon les consignes tactiques | contexte | un joueur peut recevoir plusieurs rôles ; roles.py profil se relance avec chacun | intégré |
| Ses propres indicateurs prioritaires | paramètre | modeles/roles.json, complété par prive/referentiel/roles.json | intégré |
| Ses propres pondérations | paramètre | modeles/roles.json, complété par prive/referentiel/roles.json | intégré |
| Ses propres références | paramètre | modeles/roles.json, complété par prive/referentiel/roles.json | intégré |
| Ses propres visualisations | paramètre | modeles/roles.json, complété par prive/referentiel/roles.json | intégré |
| Ses propres principes tactiques | paramètre | modeles/roles.json, complété par prive/referentiel/roles.json | intégré |
| Identifier automatiquement les positions moyennes | méthode | explorateur : positions moyennes par phase, carte de chaleur | intégré |
| Identifier les zones d'activité | méthode | explorateur : positions moyennes par phase, carte de chaleur | intégré |
| Identifier les différences entre phases de jeu | méthode | explorateur : positions moyennes par phase, carte de chaleur | intégré |
| Identifier les comportements récurrents | méthode | circuits répétés dans un match, problèmes récurrents dans boucle.py | intégré |
| Identifier les rôles probables | méthode | roles.py probables : famille de poste et niveau de confiance, modifiable dans match.json | intégré |
| Identifier les changements de rôle | méthode | place moyenne par période à comparer automatiquement | à développer |
| Identifier les rotations positionnelles | méthode | permutations à relever dans le rejeu | annotation |
| K-Means | méthode | moteur.kmoyennes, avec silhouette pour refuser des groupes qui n'existent pas | intégré |
| Traditional Goalkeeper | rôle | modeles/roles.json, famille « gardiens » | intégré |
| Shot Stopper | rôle | modeles/roles.json, famille « gardiens » | intégré |
| Sweeper Keeper | rôle | modeles/roles.json, famille « gardiens » | intégré |
| Ball-Playing Goalkeeper | rôle | modeles/roles.json, famille « gardiens » | intégré |
| Build-Up Goalkeeper | rôle | modeles/roles.json, famille « gardiens » | intégré |
| High-Line Goalkeeper | rôle | modeles/roles.json, famille « gardiens » | intégré |
| Stopper | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Cover Defender | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Ball-Playing Defender | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Progressive Centre-Back | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Wide Centre-Back | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Libero | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Aggressive Centre-Back | rôle | modeles/roles.json, famille « defenseurs centraux » | intégré |
| Defensive Full-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Attacking Full-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Inverted Full-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Wing-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Inverted Wing-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Overlapping Full-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Underlapping Full-Back | rôle | modeles/roles.json, famille « lateraux » | intégré |
| Anchor | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Holding Midfielder | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Defensive Midfielder | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Ball-Winning Midfielder | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Deep-Lying Playmaker | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Regista | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Half-Back | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Single Pivot | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Double Pivot | rôle | modeles/roles.json, famille « milieux defensifs » | intégré |
| Box-to-Box | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Central Midfielder | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Advanced Playmaker | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Mezzala | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Carrilero | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Progressive Midfielder | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Supporting Midfielder | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Half-Space Midfielder | rôle | modeles/roles.json, famille « milieux centraux » | intégré |
| Classic Number 10 | rôle | modeles/roles.json, famille « milieux offensifs » | intégré |
| Enganche | rôle | modeles/roles.json, famille « milieux offensifs » | intégré |
| Trequartista | rôle | modeles/roles.json, famille « milieux offensifs » | intégré |
| Shadow Striker | rôle | modeles/roles.json, famille « milieux offensifs » | intégré |
| Free-Roaming Playmaker | rôle | modeles/roles.json, famille « milieux offensifs » | intégré |
| Half-Space Creator | rôle | modeles/roles.json, famille « milieux offensifs » | intégré |
| Traditional Winger | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Inverted Winger | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Inside Forward | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Wide Playmaker | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Wide Target Forward | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Touchline Winger | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Half-Space Winger | rôle | modeles/roles.json, famille « ailiers » | intégré |
| Target Forward | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Advanced Forward | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Poacher | rôle | modeles/roles.json, famille « avants centres » | intégré |
| False Nine | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Complete Forward | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Pressing Forward | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Deep-Lying Forward | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Mobile Striker | rôle | modeles/roles.json, famille « avants centres » | intégré |
| Channel Runner | rôle | modeles/roles.json, famille « avants centres » | intégré |

## Modèles · composants

| Élément | Type | Où et comment | Statut |
|---|---|---|---|
| Documenté | méthode | FOOTBALL_DATA_MODELS.md | intégré |
| Testé | méthode | tests/test_moteur.py et évaluation sur matchs non vus | intégré |
| Versionné | méthode | champ « version » de chaque fichier modeles/appris | intégré |
| Reproductible | méthode | outils/entrainer.py | intégré |
| Configurable | méthode | match.json, clé « analytique » | intégré |
| Interprétable | méthode | régressions logistiques et grilles lisibles | intégré |
| Indépendant de l'interface graphique | méthode | moteur.py ne lit ni n'écrit d'interface | intégré |
| Accessible aux agents concernés | méthode | AGENTS.md | intégré |
| Position du tir | paramètre | variable du modèle xG | intégré |
| Distance au but | paramètre | variable du modèle xG | intégré |
| Angle de tir | paramètre | variable du modèle xG | intégré |
| Partie du corps | paramètre | variable du modèle xG | intégré |
| Type de situation | paramètre | variable du modèle xG | intégré |
| Pression défensive | paramètre | variable du modèle xG | intégré |
| Position des défenseurs | paramètre | variable du modèle xG | intégré |
| Position du gardien | paramètre | variable du modèle xG | intégré |
| Nombre de défenseurs entre le ballon et le but | paramètre | variable du modèle xG | intégré |
| Logistic Regression | paramètre | variable du modèle xG | intégré |
| Type de passe précédente | paramètre | présent dans la source, non retenu dans l'xG actuel | à développer |
| Type de contrôle | paramètre | présent dans la source, non retenu dans l'xG actuel | à développer |
| Phase de jeu | paramètre | non utilisée par l'xG ; coup franc direct et penalty sont séparés | à développer |
| Position de départ | paramètre | variable du modèle xPass, réutilisée pour les xA | intégré |
| Position d'arrivée | paramètre | variable du modèle xPass, réutilisée pour les xA | intégré |
| Type de passe | paramètre | variable du modèle xPass, réutilisée pour les xA | intégré |
| Distance | paramètre | variable du modèle xPass, réutilisée pour les xA | intégré |
| Angle | paramètre | variable du modèle xPass, réutilisée pour les xA | intégré |
| Position du receveur | paramètre | variable du modèle xPass, réutilisée pour les xA | intégré |
| Pression | paramètre | variable des modèles xPass | intégré |
| Pression sur le passeur | paramètre | variable des modèles xPass | intégré |
| Situation de jeu | paramètre | coup de pied arrêté ou jeu courant | intégré |
| Qualité de l'espace ciblé | paramètre | distance de l'adversaire du receveur et xT de la zone | intégré |
| Distance de passe | paramètre | variable du modèle xPass avec positions | intégré |
| Angle de passe | paramètre | variable du modèle xPass avec positions | intégré |
| Direction | paramètre | variable du modèle xPass avec positions | intégré |
| Position du passeur | paramètre | variable du modèle xPass avec positions | intégré |
| Pression sur le receveur | paramètre | variable du modèle xPass avec positions | intégré |
| Densité adverse | paramètre | variable du modèle xPass avec positions | intégré |
| Adversaires dans la ligne de passe | paramètre | variable du modèle xPass avec positions | intégré |
| 16 × 12 zones | paramètre | composant de la grille xT, modeles/appris/xt.json | intégré |
| Probabilité de tirer | paramètre | composant de la grille xT, modeles/appris/xt.json | intégré |
| Probabilité de déplacer le ballon | paramètre | composant de la grille xT, modeles/appris/xt.json | intégré |
| Probabilité de marquer sur un tir | paramètre | composant de la grille xT, modeles/appris/xt.json | intégré |
| Probabilités de transition vers les autres zones | paramètre | composant de la grille xT, modeles/appris/xt.json | intégré |
| La probabilité de marquer | paramètre | modèles vaep_marquer et vaep_encaisser ; le second est faible | intégré |
| La probabilité d'encaisser | paramètre | modèles vaep_marquer et vaep_encaisser ; le second est faible | intégré |
| Type d'action | paramètre | composant de la valeur d'action PEP | intégré |
| Position | paramètre | composant de la valeur d'action PEP | intégré |
| Risque | paramètre | composant de la valeur d'action PEP | intégré |
| Valeur offensive | paramètre | composant de la valeur d'action PEP | intégré |
| Valeur défensive | paramètre | composant de la valeur d'action PEP | intégré |
| Contexte de possession | paramètre | composant de la valeur d'action PEP | intégré |
| État du score | paramètre | non utilisé par la valeur d'action | à développer |
| Position du ballon | paramètre | options de passe et valeur attendue : la partie « passer » d'un EPV | intégré |
| Positions des joueurs | paramètre | options de passe et valeur attendue : la partie « passer » d'un EPV | intégré |
| Positions adverses | paramètre | options de passe et valeur attendue : la partie « passer » d'un EPV | intégré |
| Espaces disponibles | paramètre | options de passe et valeur attendue : la partie « passer » d'un EPV | intégré |
| Lignes de passe | paramètre | options de passe et valeur attendue : la partie « passer » d'un EPV | intégré |
| Passer | paramètre | options de passe et valeur attendue : la partie « passer » d'un EPV | intégré |
| Vitesses des joueurs | paramètre | utilisées par le contrôle du terrain, pas encore par la valeur d'une option | intégré |
| Directions des déplacements | paramètre | utilisées par le contrôle du terrain, pas encore par la valeur d'une option | intégré |
| Conduire | paramètre | EPV complet : demande un modèle appris sur des positions de nombreux matchs | modèle à entraîner |
| Conserver | paramètre | EPV complet : demande un modèle appris sur des positions de nombreux matchs | modèle à entraîner |
| Renverser | paramètre | EPV complet : demande un modèle appris sur des positions de nombreux matchs | modèle à entraîner |
| Revenir en soutien | paramètre | EPV complet : demande un modèle appris sur des positions de nombreux matchs | modèle à entraîner |
| Temps restant | paramètre | EPV complet : demande un modèle appris sur des positions de nombreux matchs | modèle à entraîner |
| Tirer | paramètre | xG depuis le lieu de la passe | intégré |
| Position des joueurs | paramètre | paramètre du contrôle du terrain (moteur.CONTROLE) | intégré |
| Vitesse | paramètre | paramètre du contrôle du terrain (moteur.CONTROLE) | intégré |
| Temps de réaction | paramètre | paramètre du contrôle du terrain (moteur.CONTROLE) | intégré |
| Vitesse maximale | paramètre | paramètre du contrôle du terrain (moteur.CONTROLE) | intégré |
| Temps nécessaire pour atteindre une position | paramètre | paramètre du contrôle du terrain (moteur.CONTROLE) | intégré |
| Temps de déplacement du ballon | paramètre | paramètre du contrôle du terrain (moteur.CONTROLE) | intégré |
| Accélération estimée | paramètre | remplacée par un temps de réaction, comme dans le modèle publié | à développer |
| Voronoi Diagram classique | méthode | moteur.voronoi, borné au terrain, poids facultatifs, image par image dans le rejeu | intégré |
| Voronoi borné aux limites du terrain | méthode | moteur.voronoi, borné au terrain, poids facultatifs, image par image dans le rejeu | intégré |
| Weighted Voronoi | méthode | moteur.voronoi, borné au terrain, poids facultatifs, image par image dans le rejeu | intégré |
| Dynamic Voronoi | méthode | moteur.voronoi, borné au terrain, poids facultatifs, image par image dans le rejeu | intégré |
| Surface dans les zones dangereuses | méthode | contrôle pondéré par la menace et courbe du contrôle | intégré |
| Contrôle géométrique par zone | méthode | contrôle pondéré par la menace et courbe du contrôle | intégré |
| Évolution des surfaces | méthode | contrôle pondéré par la menace et courbe du contrôle | intégré |
| Variation du Pitch Control | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Variation de la valeur offensive des espaces | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| L'état spatial observé | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Un état contrefactuel plausible sans le déplacement | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Création d'espaces pour les partenaires | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Augmentation du contrôle spatial | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Augmentation de la valeur offensive des zones | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Espace créé | méthode | valeur sans ballon : place réelle contre joueur resté sur place | intégré |
| Réceptions potentielles | méthode | temps disponible et ligne de passe ouverte | intégré |
| Disponibilité du joueur | méthode | temps disponible et ligne de passe ouverte | intégré |
| Espace rendu accessible | méthode | temps disponible et ligne de passe ouverte | intégré |
| Déplacements adverses | méthode | déplacement des adversaires et instabilité de leur dernière ligne | intégré |
| Déplacement des défenseurs | méthode | déplacement des adversaires et instabilité de leur dernière ligne | intégré |
| Modification de la structure adverse | méthode | déplacement des adversaires et instabilité de leur dernière ligne | intégré |
| Création de lignes de passe | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Fixation des défenseurs | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Création de supériorités | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Apparition de lignes de passe | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Augmentation des espaces libres | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Fixation d'un ou plusieurs adversaires | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Espace libéré | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Espace réellement exploité | méthode | relier un déplacement à la réaction adverse se juge à l'image | annotation |
| Espace occupé | méthode | surface de Voronoï et contrôle du joueur | intégré |
| Solutions disponibles | paramètre | zone, pression et rythme dans « conservation » ; solutions lues à part dans les options de passe | intégré |
| Qualité des lignes de passe | paramètre | zone, pression et rythme dans « conservation » ; solutions lues à part dans les options de passe | intégré |
| Zone du terrain | paramètre | zone, pression et rythme dans « conservation » ; solutions lues à part dans les options de passe | intégré |
| Position des partenaires | paramètre | zone, pression et rythme dans « conservation » ; solutions lues à part dans les options de passe | intégré |
| Vitesse de déplacement | paramètre | zone, pression et rythme dans « conservation » ; solutions lues à part dans les options de passe | intégré |
| Poisson | méthode | loi exacte des buts (Poisson-binomiale) à partir de l'xG de chaque tir | intégré |
| Modèles probabilistes calibrés | méthode | loi exacte des buts (Poisson-binomiale) à partir de l'xG de chaque tir | intégré |
| Simulation des occasions | méthode | loi exacte des buts (Poisson-binomiale) à partir de l'xG de chaque tir | intégré |
| Monte Carlo | méthode | inutile ici : le calcul exact donne le même résultat sans hasard | intégré |
| Position des adversaires | méthode | moteur.fantome : référence = place habituelle dans la même phase | intégré |
| Structure collective | méthode | moteur.fantome : référence = place habituelle dans la même phase | intégré |
| Actual Trajectory | méthode | moteur.fantome : référence = place habituelle dans la même phase | intégré |
| Reference Trajectory | méthode | moteur.fantome : référence = place habituelle dans la même phase | intégré |
| Rule-Based Models | méthode | moteur.fantome : référence = place habituelle dans la même phase | intégré |
| Principes tactiques | méthode | référence dictée par l'entraîneur, à écrire séquence par séquence | à développer |
| Métriques par 90 minutes | méthode | mesures pour 90 min et par possession, profils centrés-réduits, 450 minutes au moins | intégré |
| Métriques par possession | méthode | mesures pour 90 min et par possession, profils centrés-réduits, 450 minutes au moins | intégré |
| Métriques par opportunité | méthode | mesures pour 90 min et par possession, profils centrés-réduits, 450 minutes au moins | intégré |
| Métriques normalisées | méthode | mesures pour 90 min et par possession, profils centrés-réduits, 450 minutes au moins | intégré |
| Ajustement au temps de jeu | méthode | mesures pour 90 min et par possession, profils centrés-réduits, 450 minutes au moins | intégré |
| Ajustement au rôle | méthode | mesures pour 90 min et par possession, profils centrés-réduits, 450 minutes au moins | intégré |
| Ajustement au contexte | méthode | tableau « contextes » : réussite réelle et attendue | intégré |
| Cosine Similarity | méthode | roles.py similaires, refusé sous 10 profils | intégré |
| Similarity Score | méthode | roles.py similaires, refusé sous 10 profils | intégré |
| Similar Player List | méthode | roles.py similaires, refusé sous 10 profils | intégré |
| Role Similarity | méthode | roles.py similaires, refusé sous 10 profils | intégré |
| Player Comparison Radar | méthode | roles.py similaires, refusé sous 10 profils | intégré |
| K-Nearest Neighbors | méthode | roles.py similaires, refusé sous 10 profils | intégré |
| Tactical Similarity | méthode | même calcul par famille de mesures ou avec une autre distance | à développer |
| Technical Similarity | méthode | même calcul par famille de mesures ou avec une autre distance | à développer |
| Physical Similarity | méthode | même calcul par famille de mesures ou avec une autre distance | à développer |
| Euclidean Distance | méthode | même calcul par famille de mesures ou avec une autre distance | à développer |
| Mahalanobis Distance | méthode | même calcul par famille de mesures ou avec une autre distance | à développer |
| Clustering | méthode | moteur.kmoyennes | intégré |
| Structures de construction | méthode | structures lues par instant ; familles types à partir de plusieurs matchs | modèle à entraîner |
| Structures offensives | méthode | structures lues par instant ; familles types à partir de plusieurs matchs | modèle à entraîner |
| Structures défensives | méthode | structures lues par instant ; familles types à partir de plusieurs matchs | modèle à entraîner |
| Structures de pressing | méthode | structures lues par instant ; familles types à partir de plusieurs matchs | modèle à entraîner |
| Structures de transition | méthode | structures lues par instant ; familles types à partir de plusieurs matchs | modèle à entraîner |
| Circuits préférentiels | méthode | circuits répétés, surcharge côté ballon, renversements | intégré |
| Séquences de progression | méthode | circuits répétés, surcharge côté ballon, renversements | intégré |
| Surcharges | méthode | circuits répétés, surcharge côté ballon, renversements | intégré |
| Renversements | méthode | circuits répétés, surcharge côté ballon, renversements | intégré |
| Rotations positionnelles | méthode | à relever dans le rejeu | annotation |
| Mouvements coordonnés | méthode | à relever dans le rejeu | annotation |

