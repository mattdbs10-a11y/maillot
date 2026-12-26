# État de l'intégration

Fichier produit par `python3 outils/metriques.py documenter` à partir de `modeles/metriques.csv`. Ne pas modifier à la main.

| Statut | Éléments | Sens |
|---|---|---|
| calculé | 568 | calculé par les outils dès que les données sont là |
| intégré | 281 | fonction, filtre ou paramètre présent dans les outils |
| couvert | 139 | lu à travers la mesure la plus proche, indiquée dans « voir » |
| annotation | 72 | à relever à la main dans la vidéo, puis à inscrire dans mesures_annotees.csv |
| à développer | 33 | calculable avec nos données, pas encore programmé |
| modèle à entraîner | 38 | demande un apprentissage que nos données ne permettent pas encore |
| donnée absente | 10 | demande une donnée que la vidéo seule ne fournit pas |
| **total** | **1141** | |

## Par module

| Module | calculé | intégré | couvert | annotation | à développer | modèle à entraîner | donnée absente |
|---|---|---|---|---|---|---|---|
| Collectif · structure | 23 |  | 6 |  |  |  |  |
| Collectif · espace et supériorités | 30 |  | 10 | 4 |  |  |  |
| Collectif · possession | 19 |  | 7 |  | 1 |  |  |
| Collectif · progression | 29 |  | 12 |  |  |  |  |
| Collectif · création et finition | 32 |  | 12 | 2 |  | 1 |  |
| Collectif · pressing | 24 |  | 13 |  |  |  |  |
| Collectif et joueur · défense | 36 |  | 9 | 5 |  |  | 2 |
| Collectif · transitions | 38 |  | 6 |  |  |  |  |
| Collectif · réseau de passes | 24 |  | 17 |  |  |  |  |
| Physique · équipe et joueur | 42 |  | 8 |  | 5 |  | 3 |
| Collectif · évolution dans le match | 14 |  | 6 |  |  |  |  |
| Collectif · coups de pied arrêtés | 7 |  | 1 | 14 |  |  |  |
| Joueur · avec ballon | 36 |  | 8 | 3 |  |  |  |
| Joueur · sans ballon | 39 |  | 16 | 12 |  |  |  |
| Joueur · décision | 15 |  | 8 | 1 | 4 |  |  |
| Joueur · gardien | 5 |  |  | 7 |  |  |  |
| Joueur · prises d'information | 4 |  |  | 5 |  |  | 1 |
| Modèles et science des données |  |  |  | 2 | 6 | 26 | 2 |
| Visualisations | 151 |  |  | 2 | 3 | 1 | 1 |
| Fonctions transversales |  | 89 |  | 4 | 2 |  | 1 |
| Rôles |  | 75 |  | 1 | 1 |  |  |
| Modèles · composants |  | 117 |  | 10 | 11 | 10 |  |

« Calculé » veut dire que l'outil sait le faire. La valeur n'apparaît que si le match contient les données demandées. Un test vérifie que chaque entrée « calculé » sort réellement du moteur.

## À relever à la main

| Élément | Ce qui manque |
|---|---|
| Supériorité positionnelle (`positional_superiority`) | relevé à la main dans la vidéo, avec les séquences vues |
| Supériorité qualitative (`qualitative_superiority`) | relevé à la main dans la vidéo, avec les séquences vues |
| Supériorité dynamique (`dynamic_superiority`) | relevé à la main dans la vidéo, avec les séquences vues |
| Espace utilisé (`space_exploitation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Surcharger pour isoler (`overload_to_isolate`) | relevé à la main dans la vidéo, avec les séquences vues |
| Position du gardien au tir (`goalkeeper_position_at_shot`) | relevé à la main dans la vidéo, avec les séquences vues |
| Erreurs défensives (`defensive_errors`) | relevé à la main dans la vidéo, avec les séquences vues |
| Anticipation défensive (`defensive_anticipation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Respect de la ligne (`defensive_line_compliance`) | relevé à la main dans la vidéo, avec les séquences vues |
| Coordination de la ligne (`defensive_line_coordination`) | relevé à la main dans la vidéo, avec les séquences vues |
| Tirs ou passes contrés (`blocks`) | relevé à la main dans la vidéo, avec les séquences vues |
| Précision du ballon arrêté (`delivery_accuracy`) | relevé à la main dans la vidéo, avec les séquences vues |
| Zone de chute (`delivery_zone`) | relevé à la main dans la vidéo, avec les séquences vues |
| Rendement de la zone visée (`target_zone_efficiency`) | relevé à la main dans la vidéo, avec les séquences vues |
| Courses et écrans (`runs_and_blocks`) | relevé à la main dans la vidéo, avec les séquences vues |
| Appels leurres (`decoy_runs`) | relevé à la main dans la vidéo, avec les séquences vues |
| Positions de départ (`starting_position`) | relevé à la main dans la vidéo, avec les séquences vues |
| Positions d'arrivée (`finishing_position`) | relevé à la main dans la vidéo, avec les séquences vues |
| Efficacité du marquage (`marking_efficiency`) | relevé à la main dans la vidéo, avec les séquences vues |
| Efficacité de la zone (`zonal_marking_efficiency`) | relevé à la main dans la vidéo, avec les séquences vues |
| Efficacité de l'individuelle (`man_marking_efficiency`) | relevé à la main dans la vidéo, avec les séquences vues |
| Efficacité du marquage mixte (`mixed_marking_efficiency`) | relevé à la main dans la vidéo, avec les séquences vues |
| Organisation défensive (`defensive_organisation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Organisation offensive (`offensive_organisation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Réussite des combinaisons (`set_piece_routine_success`) | relevé à la main dans la vidéo, avec les séquences vues |
| Contrôles manqués (`miscontrols`) | relevé à la main dans la vidéo, avec les séquences vues |
| Qualité du premier contact (`first_touch_quality`) | relevé à la main dans la vidéo, avec les séquences vues |
| Remises (`lay_off_passes`) | relevé à la main dans la vidéo, avec les séquences vues |
| Appels non servis (`offers_not_received`) | relevé à la main dans la vidéo, avec les séquences vues |
| Moment du soutien (`support_timing`) | relevé à la main dans la vidéo, avec les séquences vues |
| Courses dans le dos du regard (`blind_side_runs`) | relevé à la main dans la vidéo, avec les séquences vues |
| Contre-appels (`counter_movements`) | relevé à la main dans la vidéo, avec les séquences vues |
| Courses de troisième homme (`third_man_runs`) | relevé à la main dans la vidéo, avec les séquences vues |
| Ligne de passe ouverte par un appel (`passing_lane_created`) | relevé à la main dans la vidéo, avec les séquences vues |
| Supériorité numérique créée (`numerical_superiority_created`) | relevé à la main dans la vidéo, avec les séquences vues |
| Supériorité positionnelle créée (`positional_superiority_created`) | relevé à la main dans la vidéo, avec les séquences vues |
| Structure adverse déformée (`defensive_structure_disruption`) | relevé à la main dans la vidéo, avec les séquences vues |
| Adaptation du placement (`positional_adaptability`) | relevé à la main dans la vidéo, avec les séquences vues |
| Permutations (`positional_rotation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Conservation dos au but (`hold_up_play`) | relevé à la main dans la vidéo, avec les séquences vues |
| Adaptation des choix (`decision_adaptability`) | relevé à la main dans la vidéo, avec les séquences vues |
| Placement avant le tir (`positioning_before_shot`) | relevé à la main dans la vidéo, avec les séquences vues |
| But couvert (`goal_coverage`) | relevé à la main dans la vidéo, avec les séquences vues |
| Centres captés (`crosses_claimed`) | relevé à la main dans la vidéo, avec les séquences vues |
| Centres interceptés (`cross_interception_rate`) | relevé à la main dans la vidéo, avec les séquences vues |
| Sorties (`sweeping_actions`) | relevé à la main dans la vidéo, avec les séquences vues |
| Actions hors surface (`actions_outside_penalty_area`) | relevé à la main dans la vidéo, avec les séquences vues |
| Couverture de la profondeur (`depth_coverage`) | relevé à la main dans la vidéo, avec les séquences vues |
| Orientation à la réception (`receiving_orientation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Orientation du corps (`body_orientation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Fréquence des prises d'information (`scanning_frequency`) | relevé à la main dans la vidéo, avec les séquences vues |
| Direction du premier contact (`first_touch_direction`) | relevé à la main dans la vidéo, avec les séquences vues |
| Avantage du premier contact (`first_touch_advantage`) | relevé à la main dans la vidéo, avec les séquences vues |
| Réussite d'un circuit (`pattern_success_rate`) | relevé à la main dans la vidéo, avec les séquences vues |
| Écart de moment (`timing_deviation`) | relevé à la main dans la vidéo, avec les séquences vues |
| Carte des défenseurs déplacés (`defender_displacement_map`) | relevé à la main dans la vidéo, avec les séquences vues |
| Carte des ombres de marquage (`cover_shadow_map`) | relevé à la main dans la vidéo, avec les séquences vues |
| Du rôle du joueur (`du_role_du_joueur`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Des principes de jeu (`des_principes_de_jeu`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Du score (`du_score`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Du temps restant (`du_temps_restant`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Identifier les rotations positionnelles (`identifier_les_rotations_positionnelles`) | séquences relevées à la vidéo : le croisement de deux joueurs suivis ne prouve pas une rotation voulue |
| Création de lignes de passe (`creation_de_lignes_de_passe`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Fixation des défenseurs (`fixation_des_defenseurs`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Création de supériorités (`creation_de_superiorites`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Apparition de lignes de passe (`apparition_de_lignes_de_passe`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Augmentation des espaces libres (`augmentation_des_espaces_libres`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Fixation d'un ou plusieurs adversaires (`fixation_d_un_ou_plusieurs_adversaires`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Espace libéré (`espace_libere`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Espace réellement exploité (`espace_reellement_exploite`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Rotations positionnelles (`rotations_positionnelles`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |
| Mouvements coordonnés (`mouvements_coordonnes`) | séquences relevées à la vidéo et inscrites dans mesures_annotees.csv, au moins deux exemples et un contre-exemple |

## Calculable, pas encore programmé

| Élément | Ce qui manque |
|---|---|
| xT par phase (`xt_by_phase_of_play`) | possessions codées et actions codées avec lieu (evenements.csv) |
| Accélération maximale (`maximum_acceleration`) | positions suivies sans saut |
| Freinage maximal (`maximum_deceleration`) | positions suivies sans saut |
| Profil d'accélération (`acceleration_profile`) | positions suivies sans saut |
| Profil de freinage (`deceleration_profile`) | positions suivies sans saut |
| Indice de fatigue (`fatigue_proxy`) | positions suivies sans saut |
| Valeur d'une conduite (`carry_option_quality`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Risque sous pression (`risque_sous_pression`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Risque par type d'action (`risque_selon_le_type_d_action`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Risque par phase (`risque_selon_la_phase_de_jeu`) | passe localisée, au moins 7 partenaires et 8 adversaires visibles |
| Écart de couverture (`defensive_coverage_difference`) | aucune donnée nouvelle : comparer la place réelle à la place de couverture calculée, à programmer après contrôle du suivi |
| Écart de contrôle (`pitch_control_difference`) | aucune donnée nouvelle : écart entre contrôle réel et contrôle du joueur moyen à la même place, à programmer |
| Points attendus sur la saison (`season_xpts`) | xG de tous nos matchs, dans la boucle ; la formule par match existe |
| Points réels moins attendus (`actual_points_minus_xpts`) | xG et résultat de tous nos matchs |
| xG d'un circuit (`pattern_xg`) | assez de tirs après un même circuit : plusieurs matchs codés |
| Évolution d'un circuit (`pattern_evolution`) | plusieurs matchs codés avec les mêmes joueurs |
| Trajets sur coup de pied arrêté (`set_piece_movement_map`) | actions marquées « cpa » dans qualificatifs.csv |
| Placement au premier contact (`set_piece_final_positions`) | actions marquées « cpa » dans qualificatifs.csv |
| Comparaison des combinaisons (`routine_comparison`) | actions marquées « cpa » dans qualificatifs.csv |
| L'équipe joue en supériorité numérique (`l_equipe_joue_en_superiorite_numerique`) | cartons dans moments.csv ; filtre à programmer |
| L'équipe joue en infériorité numérique (`l_equipe_joue_en_inferiorite_numerique`) | cartons dans moments.csv ; filtre à programmer |
| Identifier les changements de rôle (`identifier_les_changements_de_role`) | rôles probables calculés par tranche de match, à programmer |
| Type de passe précédente (`type_de_passe_precedente`) | variable à ajouter au modèle xG puis à réapprendre avec outils/entrainer.py |
| Type de contrôle (`type_de_controle`) | à coder dans qualificatifs.csv, puis à réapprendre |
| Phase de jeu (`phase_de_jeu`) | variable à ajouter au modèle puis à réapprendre |
| État du score (`etat_du_score`) | variable à ajouter au modèle puis à réapprendre |
| Accélération estimée (`acceleration_estimee`) | positions sans saut et sans bruit : GPS, ou suivi vidéo contrôlé |
| Principes tactiques (`principes_tactiques`) | modèle de jeu validé par l'entraîneur, chaque principe relié à ses mesures |
| Tactical Similarity (`tactical_similarity`) | distance séparée sur les mesures tactiques : au moins 10 joueurs à 450 minutes |
| Technical Similarity (`technical_similarity`) | distance séparée sur les mesures techniques : au moins 10 joueurs à 450 minutes |
| Physical Similarity (`physical_similarity`) | distance séparée sur les mesures physiques : au moins 10 joueurs mesurés avec le même appareil |
| Euclidean Distance (`euclidean_distance`) | variante de la similarité cosinus déjà calculée ; au moins 10 joueurs à 450 minutes |
| Mahalanobis Distance (`mahalanobis_distance`) | covariance fiable : bien plus de joueurs que de mesures |

## Modèles à entraîner

| Élément | Ce qui manque |
|---|---|
| xA de passe (`xa_base_sur_la_probabilite_qu_une_passe_devienne_decisive`) | apprendre un modèle passe-but ; la version « xG assisté » est calculée |
| Modèles de séquence (`sequence_models`) | des dizaines de matchs de positions complètes à notre niveau |
| LSTM (`lstm`) | des dizaines de matchs de positions complètes |
| Transformers (`transformers`) | des dizaines de matchs de positions complètes |
| Réseaux de neurones sur graphes (`graph_neural_networks`) | des dizaines de matchs de positions complètes |
| Apprentissage par imitation (`imitation_learning`) | des dizaines de matchs de positions d'une équipe de référence |
| Mélanges gaussiens (`gaussian_mixture_models`) | plusieurs matchs ; K-means suffit aujourd'hui |
| DBSCAN (`dbscan`) | plusieurs matchs |
| HDBSCAN (`hdbscan`) | plusieurs matchs |
| Regroupement hiérarchique (`hierarchical_clustering`) | plusieurs matchs |
| Modèles de Markov cachés (`hidden_markov_models`) | plusieurs matchs suivis |
| Alignement temporel (`dynamic_time_warping`) | plusieurs séquences du même type |
| Réduction de dimension (`dimensionality_reduction`) | profils de plusieurs matchs |
| ACP (`pca`) | profils de plusieurs matchs |
| UMAP (`umap`) | profils de nombreux joueurs |
| Forêt aléatoire (`random_forest`) | bibliothèque scikit-learn ; à retenir seulement si elle bat la régression sur les matchs non vus |
| Gradient boosting (`gradient_boosting`) | bibliothèque scikit-learn ; même condition |
| XGBoost (`xgboost`) | bibliothèque xgboost ; même condition |
| LightGBM (`lightgbm`) | bibliothèque lightgbm ; même condition |
| Regroupement de séquences (`sequence_clustering`) | plusieurs matchs codés |
| Regroupement de réseaux (`graph_clustering`) | plusieurs matchs codés |
| Bibliothèque de circuits (`tactical_pattern_library`) | plusieurs matchs codés |
| Familles de structures (`formation_clusters`) | plusieurs matchs suivis |
| Familles de constructions (`build_up_clusters`) | plusieurs matchs codés |
| Familles de pressing (`pressing_clusters`) | plusieurs matchs suivis |
| Familles de transitions (`transition_clusters`) | plusieurs matchs codés |
| Familles d'enchaînements (`passing_sequence_clusters`) | plusieurs matchs codés |
| Carte des profils proches (`player_similarity_map`) | au moins 10 joueurs à 450 minutes |
| Conduire (`conduire`) | valeur d'une conduite : des dizaines de matchs de positions complètes |
| Conserver (`conserver`) | valeur d'une attente ballon au pied : des dizaines de matchs de positions complètes |
| Renverser (`renverser`) | évalué aujourd'hui comme une passe ; valeur propre : des dizaines de matchs de positions complètes |
| Revenir en soutien (`revenir_en_soutien`) | évalué aujourd'hui comme une passe ; valeur propre : des dizaines de matchs de positions complètes |
| Temps restant (`temps_restant`) | variable à apprendre sur les données ouvertes, avec le score |
| Structures de construction (`structures_de_construction`) | plusieurs matchs suivis, au moins 30 séquences du même type |
| Structures offensives (`structures_offensives`) | plusieurs matchs suivis, au moins 30 séquences du même type |
| Structures défensives (`structures_defensives`) | plusieurs matchs suivis, au moins 30 séquences du même type |
| Structures de pressing (`structures_de_pressing`) | plusieurs matchs suivis, au moins 30 séquences du même type |
| Structures de transition (`structures_de_transition`) | plusieurs matchs suivis, au moins 30 séquences du même type |

## Donnée que la vidéo seule ne donne pas

| Élément | Ce qui manque |
|---|---|
| xT évité (`xt_prevented`) | modèle défensif appris sur des positions complètes de nombreux matchs |
| xG évité (`xg_prevented`) | modèle défensif appris sur des positions complètes de nombreux matchs |
| Capacité à répéter les sprints (`repeated_sprint_ability`) | résultat d'un test physique individuel |
| Puissance métabolique (`metabolic_power_estimation`) | GPS à 10 Hz ou plus ; l'accélération lue en vidéo est trop bruitée |
| Distance à haute charge métabolique (`high_metabolic_load_distance`) | GPS à 10 Hz ou plus |
| Champ de vision (`visual_field_estimation`) | orientation de la tête, image serrée ou capteur |
| Vitesse du ballon (`vitesse_du_ballon`) | suivi du ballon à l'image |
| Classement attendu (`expected_league_table`) | xG de tous les matchs du championnat |
| Radar en percentiles (`percentile_radar`) | population de référence : même poste, même niveau, même méthode, au moins 10 joueurs à 450 minutes |
| Des seuils relatifs à la vitesse maximale (`des_seuils_relatifs_a_la_vitesse_maximale`) | positions suivies sans saut |
