"""Explorateur interactif (rejeu.html) et rapport PDF de l'analyse avancée. Un seul dessinateur : modeles/explorateur.js."""
import base64
import html
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

import moteur as M
import statistiques as st

RACINE = Path(__file__).resolve().parent.parent
EQ, AUTRE = ("nous", "adverse"), {"nous": "adverse", "adverse": "nous"}

# vue : (famille, titre, type, réglages). Types : actions (flèches), points, chaleur, zones, temps, bandes, barres, matrice, reseau, radar, rose, grille, decision, rejeu
A = lambda f, **k: ("actions", {"f": f, **k})
P = lambda f, **k: ("points", {"f": f, **k})
H = lambda src, **k: ("chaleur", {"src": src, **k})
T = lambda *s, **k: ("temps", {"s": list(s), **k})
VUES = {
    "terrain_2d_interactif": ("Collectif", "Rejeu 2D interactif", "rejeu", {}),
    "position_moyenne_des_joueurs": ("Collectif", "Positions moyennes", "moyennes", {}),
    "position_moyenne_par_phase_de_jeu": ("Collectif", "Positions moyennes : avec et sans ballon", "moyennes", {"phase": 1}),
    "heatmaps_collectives": ("Collectif", "Carte de chaleur collective", *H("pos")),
    "convex_hull": ("Collectif", "Enveloppe de l'équipe", "rejeu", {"c": ["bloc"]}),
    "voronoi_diagram": ("Collectif", "Voronoï", "rejeu", {"c": ["voronoi"]}),
    "pitch_control_map": ("Collectif", "Contrôle du terrain, image par image", "rejeu", {"c": ["controle"]}),
    "dynamic_formation_map": ("Collectif", "Lignes et structure dynamiques", "rejeu", {"c": ["lignes"]}),
    "spatial_dominance_map": ("Collectif", "Domination de l'espace, moyenne", "grille", {"g": "controle"}),
    "free_space_map": ("Collectif", "Espaces libres, moyenne (loin de tout adversaire)", "grille", {"g": "libre"}),
    "numerical_superiority_map": ("Collectif", "Supériorité numérique par zone", "zones", {"g": "sup"}),
    "team_centroid_evolution": ("Collectif", "Centre de l'équipe (m)", *T("centre_x")),
    "defensive_line_evolution": ("Collectif", "Hauteur de la dernière ligne (m)", *T("ligne_basse")),
    "interline_distance_evolution": ("Collectif", "Distance entre les lignes (m)", *T("interligne")),
    "team_width_evolution": ("Collectif", "Largeur (m)", *T("largeur")),
    "team_length_evolution": ("Collectif", "Profondeur (m)", *T("profondeur")),
    "formation_evolution_timeline": ("Collectif", "Structure lue au fil du temps", "bandes", {"s": "systeme"}),
    "pass_map": ("Possession", "Carte des passes", *A("passe")),
    "progressive_pass_map": ("Possession", "Passes progressives", *A("passe prog reussi")),
    "progressive_carry_map": ("Possession", "Conduites progressives", *A("conduite prog")),
    "line_breaking_pass_map": ("Possession", "Passes qui cassent une ligne", *A("passe casse reussi")),
    "packing_map": ("Possession", "Adversaires éliminés par passe", *A("passe reussi", w="pack")),
    "possession_flow_map": ("Possession", "Flux du ballon entre zones", "flux", {}),
    "passing_direction_map": ("Possession", "Direction des passes", "rose", {}),
    "build_up_pattern_map": ("Possession", "Construction depuis le premier tiers", *A("passe sortie")),
    "final_third_entry_map": ("Possession", "Entrées dans le dernier tiers", *A("tiers3 reussi")),
    "box_entry_map": ("Possession", "Entrées dans la surface", *A("surface reussi")),
    "xt_heatmap": ("Possession", "Menace gagnée par zone de départ", *H("ev", f="reussi", p="xt")),
    "xt_flow_map": ("Possession", "Passes qui créent de la menace", *A("passe reussi", w="xt")),
    "possession_sequence_timeline": ("Possession", "Possessions au fil du temps", "bandes", {"s": "possessions"}),
    "zone_to_zone_passing_matrix": ("Possession", "Passes d'une zone à l'autre", "matrice", {"m": "zones"}),
    "shot_map": ("Finition", "Tirs", *P("tir")),
    "xg_shot_map": ("Finition", "Tirs, taille selon l'xG", *P("tir", r="xg")),
    "shot_density_map": ("Finition", "Densité des tirs", *H("ev", f="tir")),
    "goal_map": ("Finition", "Buts", *P("but")),
    "assist_map": ("Finition", "Passes décisives", *A("decisive")),
    "chance_creation_map": ("Finition", "Dernières passes avant un tir", *A("cle")),
    "cutback_map": ("Finition", "Centres en retrait", *A("retrait")),
    "cross_map": ("Finition", "Centres", *A("centre")),
    "box_occupation_map": ("Finition", "Présence dans la surface, ballon à nous", *H("pos", ph="avec", surface=1)),
    "attacking_sequence_map": ("Finition", "Actions des possessions terminées par un tir", *A("seqtir")),
    "xg_timeline": ("Finition", "xG au fil du temps", *T("xg_cumule")),
    "cumulative_xg_chart": ("Finition", "xG cumulé", *T("xg_cumule")),
    "xg_chain_network": ("Finition", "Réseau des possessions terminées par un tir", "reseau", {"f": "seqtir"}),
    "pressing_heatmap": ("Défense", "Zones de pression", *H("ev", f="pression")),
    "pressure_map": ("Défense", "Pressions", *P("pression")),
    "high_turnover_map": ("Défense", "Ballons gagnés haut", *P("recup haute")),
    "recovery_map": ("Défense", "Récupérations", *P("recup")),
    "interception_map": ("Défense", "Interceptions", *P("interception")),
    "tackle_map": ("Défense", "Tacles", *P("tacle")),
    "defensive_block_map": ("Défense", "Bloc sans ballon", *H("pos", ph="sans")),
    "rest_defence_map": ("Défense", "Joueurs derrière le ballon quand on attaque", *H("reste")),
    "defensive_vulnerability_map": ("Défense", "Zones contrôlées par l'adversaire quand il a le ballon", "grille", {"g": "vulnerable"}),
    "pressing_trigger_timeline": ("Défense", "Pressions au fil du temps", *P("pression", temps=1)),
    "ppda_evolution_chart": ("Défense", "PPDA glissant", *T("rolling_ppda")),
    "ball_recovery_map": ("Transitions", "Début des possessions gagnées", *P("gain")),
    "ball_loss_map": ("Transitions", "Pertes", *P("perte")),
    "counterattack_map": ("Transitions", "Actions dans les 15 s après récupération", *A("transition")),
    "counterpressing_map": ("Transitions", "Pressions dans les 5 s après perte", *P("contrepression")),
    "transition_sequence_map": ("Transitions", "Enchaînements après récupération", *A("transition")),
    "recovery_time_chart": ("Transitions", "Temps pour récupérer le ballon (s)", "barres", {"b": "recup"}),
    "transition_xg_timeline": ("Transitions", "xG en transition, cumulé", *T("xg_transition")),
    "rest_defence_at_ball_loss": ("Transitions", "Placement à la perte", "rejeu", {"aller": "perte"}),
    "dynamic_transition_animation": ("Transitions", "Rejeu des transitions", "rejeu", {"aller": "perte", "c": ["bloc"]}),
    "transition_vulnerability_heatmap": ("Transitions", "Danger des pertes selon le lieu", *H("ev", f="perte", p="danger")),
    "passing_network": ("Réseau", "Réseau de passes", "reseau", {}),
    "directed_passing_network": ("Réseau", "Réseau orienté", "reseau", {"dir": 1}),
    "weighted_passing_network": ("Réseau", "Réseau pondéré par le volume", "reseau", {"dir": 1}),
    "progressive_passing_network": ("Réseau", "Réseau des passes progressives", "reseau", {"f": "prog", "dir": 1}),
    "xt_passing_network": ("Réseau", "Réseau pondéré par la menace", "reseau", {"p": "xt", "dir": 1}),
    "passing_matrix": ("Réseau", "Qui donne à qui", "matrice", {"m": "joueurs"}),
    "player_connectivity_graph": ("Réseau", "Nombre de partenaires reliés", "barres", {"b": "degree_centrality"}),
    "passing_cluster_map": ("Réseau", "Sous-groupes de passes", "reseau", {"grp": 1}),
    "network_evolution_timeline": ("Réseau", "Passes réussies cumulées", *T("passes_cumulees")),
    "speed_distribution_chart": ("Physique", "Distance par zone de vitesse (m)", "barres", {"b": "zones_vitesse"}),
    "distance_by_phase_of_play": ("Physique", "Distance avec et sans ballon (m)", "barres", {"b": "phases"}),
    "team_physical_timeline": ("Physique", "Distance par minute et par joueur suivi (m/min)", *T("physique")),
    "sprint_map": ("Physique", "Sprints", *A("sprint")),
    "acceleration_map": ("Physique", "Accélérations", *P("acceleration")),
    "deceleration_map": ("Physique", "Freinages", *P("deceleration")),
    "high_intensity_heatmap": ("Physique", "Zones de course rapide", *H("rapide")),
    "peak_demands_chart": ("Physique", "Minute la plus exigeante (m/min)", "barres", {"b": "peak_1_minute_demands"}),
    "physical_output_comparison": ("Physique", "Distance par minute (m)", "barres", {"b": "distance_per_minute"}),
    "match_momentum_chart": ("Temps", "Momentum : xT gagné moins concédé", *T("momentum", zero=1)),
    "rolling_xg_chart": ("Temps", "xG glissant", *T("rolling_xg")),
    "rolling_xt_chart": ("Temps", "xT glissant", *T("rolling_xt")),
    "possession_evolution": ("Temps", "Possession glissante (%)", *T("rolling_possession")),
    "field_tilt_evolution": ("Temps", "Field tilt glissant (%)", *T("rolling_field_tilt")),
    "ppda_evolution": ("Temps", "PPDA glissant", *T("rolling_ppda")),
    "game_state_timeline": ("Temps", "État du score", "bandes", {"s": "score"}),
    "substitution_impact_timeline": ("Temps", "xT glissant et changements", *T("rolling_xt", moments=1)),
    "corner_delivery_map": ("Coups de pied arrêtés", "Corners", *A("cpa_corner")),
    "free_kick_delivery_map": ("Coups de pied arrêtés", "Coups francs", *A("cpa_coup_franc")),
    "first_contact_map": ("Coups de pied arrêtés", "Premier contact", *P("premier_contact", fin=1)),
    "second_ball_map": ("Coups de pied arrêtés", "Second ballon", *P("second_ballon", fin=1)),
    "set_piece_xg_map": ("Coups de pied arrêtés", "Tirs sur coup de pied arrêté", *P("tir cpa", r="xg")),
    "set_piece_starting_positions": ("Coups de pied arrêtés", "Placement au départ", "rejeu", {"aller": "cpa"}),
    "dynamic_set_piece_replay": ("Coups de pied arrêtés", "Rejeu des coups de pied arrêtés", "rejeu", {"aller": "cpa"}),
    "player_radar": ("Joueur", "Profil du joueur", "radar", {"m": ["successful_passes", "progressive_passes", "xt_added", "touches", "ball_recoveries", "pressures", "distance_per_minute", "time_spent_available"]}),
    "player_heatmap": ("Joueur", "Carte de chaleur", *H("pos")),
    "touch_map": ("Joueur", "Ballons touchés", *P("touche")),
    "carry_map": ("Joueur", "Conduites", *A("conduite")),
    "defensive_action_map": ("Joueur", "Actions défensives", *P("def")),
    "run_map": ("Joueur", "Courses sans ballon", *A("course")),
    "receiving_map": ("Joueur", "Ballons reçus", *P("reception")),
    "performance_timeline": ("Joueur", "Valeur d'action cumulée", *T("valeur_cumulee")),
    "player_comparison": ("Joueur", "Comparer sur une mesure", "barres", {"b": "*"}),
    "individual_pass_map": ("Joueur", "Passes", *A("passe")),
    "xpass_map": ("Joueur", "Passes selon leur difficulté", *A("passe", c="xp")),
    "dribble_map": ("Joueur", "Dribbles", *P("dribble")),
    "turnover_map": ("Joueur", "Ballons perdus", *P("perte")),
    "passing_direction_radar": ("Joueur", "Direction des passes", "rose", {}),
    "pass_length_distribution": ("Joueur", "Longueur des passes", "barres", {"b": "longueurs"}),
    "off_ball_run_map": ("Sans ballon", "Courses sans ballon", *A("course")),
    "run_classification_map": ("Sans ballon", "Courses par type", *A("course", c="genre")),
    "between_lines_availability_map": ("Sans ballon", "Présence entre les lignes adverses", *H("entre")),
    "space_creation_map": ("Sans ballon", "Espace créé pour les partenaires (points)", "barres", {"b": "space_created_for_teammates"}),
    "receiving_availability_map": ("Sans ballon", "Temps disponible pour recevoir (%)", "barres", {"b": "time_spent_available"}),
    "off_ball_xt_map": ("Sans ballon", "Valeur sans ballon (points)", "barres", {"b": "off_ball_value"}),
    "player_pitch_control_map": ("Sans ballon", "Terrain contrôlé par joueur (%)", "barres", {"b": "individual_pitch_control"}),
    "movement_sequence_animation": ("Sans ballon", "Rejeu avec traces de course", "rejeu", {"c": ["traces"]}),
    "positional_discipline_timeline": ("Sans ballon", "Écart à la place habituelle (m)", *T("ecart")),
    "decision_map": ("Décision", "Options au moment de chaque passe", "decision", {}),
    "available_options_map": ("Décision", "Solutions disponibles", "decision", {}),
    "passing_probability_map": ("Décision", "Probabilité de réussite par solution", "decision", {"v": "p"}),
    "passing_lane_map": ("Décision", "Lignes de passe", "decision", {"v": "p"}),
    "risk_reward_map": ("Décision", "Gain et risque par solution", "decision", {"v": "risque"}),
    "expected_action_value_map": ("Décision", "Valeur attendue par solution", "decision", {"v": "valeur"}),
    "decision_comparison": ("Décision", "Regret moyen par joueur", "barres", {"b": "decision_regret"}),
    "best_option_vs_chosen_option": ("Décision", "Choix et meilleure solution du modèle", "decision", {"v": "valeur"}),
    "decision_regret_timeline": ("Décision", "Regret au fil du temps", *T("regret")),
    "decision_under_pressure_radar": ("Décision", "Décider sous pression", "radar", {"m": ["pressured_receptions", "pressure_escape_rate", "decision_under_pressure", "free_player_identification", "forward_options"]}),
    "player_shot_map": ("Joueur", "Tirs du joueur", *P("tir")),
    "player_xg_map": ("Joueur", "Tirs du joueur, taille selon l'xG", *P("tir", r="xg")),
    "player_xa_map": ("Joueur", "Passes menant à un tir", *A("cle")),
    "player_xt_map": ("Joueur", "Menace créée par passe", *A("passe reussi", w="xt")),
    "player_vaep_map": ("Joueur", "Passes selon le VAEP simplifié", *A("passe", c="vaep")),
    "offensive_contribution_timeline": ("Joueur", "Menace créée, cumulée", *T("xt_cumule")),
    "offensive_contribution_radar": ("Joueur", "Contribution offensive", "radar", {"m": ["xt_added", "progressive_passes", "key_passes", "total_shots", "xt_received", "shot_creating_actions"]}),
    "goal_contribution_network": ("Joueur", "Réseau des possessions terminées par un tir", "reseau", {"f": "seqtir", "dir": 1}),
    "counterpressure_map": ("Joueur", "Pressions après perte", *P("contrepression")),
    "defensive_coverage_map": ("Joueur", "Zone couverte sans ballon", *H("pos", ph="sans")),
    "recovery_run_map": ("Joueur", "Courses de repli", *A("repli")),
    "defensive_positioning_timeline": ("Joueur", "Hauteur du joueur (m)", *T("hauteur")),
    "player_speed_timeline": ("Joueur", "Vitesse (km/h)", *T("vitesse")),
    "tactical_run_map": ("Joueur", "Courses par type", *A("course", c="genre")),
    "physical_performance_radar": ("Joueur", "Profil physique", "radar", {"m": ["distance_per_minute", "maximum_speed", "high_speed_running_distance", "accelerations", "decelerations", "sprint_count"]}),
    "speed_by_phase_of_play": ("Joueur", "Vitesse moyenne avec et sans ballon (km/h)", "barres", {"b": "vitesse_phase"}),
    "xt_map": ("Modèles", "Valeur xT de chaque zone", "grille", {"g": "xt"}),
    "pitch_control_evolution": ("Modèles", "Part du terrain contrôlée (%)", *T("controle")),
    "ghosting_replay": ("Modèles", "Place réelle et place habituelle", "rejeu", {"c": ["fantome"]}),
}
RAPPORT = ["position_moyenne_par_phase_de_jeu", "spatial_dominance_map", "team_width_evolution", "defensive_line_evolution", "possession_flow_map", "progressive_pass_map", "line_breaking_pass_map", "xt_flow_map", "passing_network", "xg_shot_map", "pressure_map", "ball_loss_map",
           "counterattack_map", "run_classification_map", "decision_map", "match_momentum_chart", "physical_output_comparison"]


def _r(v, n=1):
    return None if v is None else [round(float(q), n) for q in v]


def _t(g):
    """Grille du moteur (par colonnes) vers l'ordre de lecture du dessinateur (par lignes)."""
    return np.asarray(g).reshape(35, 22).T.ravel()


def donnees(x):
    """Tout ce que le dessinateur lit. Coordonnées : chaque équipe attaque vers la droite."""
    E = []
    def ajoute(e, j, t, f, a, b=None, **k):
        E.append({"e": e, "j": j, "t": round(float(t), 2), "f": f, "a": _r(a), **({"b": _r(b)} if b is not None else {}), **{c: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for c, v in k.items() if v is not None}})
    trans = [(p["prise"], p["prise"] + x.r["fenetre_contre_attaque_s"], p["seq"]) for q in EQ for p in x.pertes[q]]
    for e in sorted(x.ev, key=lambda e: e["t"]):
        if e["A"] is None:
            continue
        a, b, Q, s = e["A"], e["B"], e["Q"], e["seq"]
        f = [{"recuperation": "recup"}.get(e["type"], e["type"]), "touche"]
        if e["resultat"] in ("reussi", "but"):
            f.append(e["resultat"])
        if e["type"] in ("tacle", "interception", "degagement", "faute", "recuperation", "duel"):
            f.append("def")
        if e["type"] == "recuperation" and M.distance_but(*a) <= 40:
            f.append("haute")
        if b is not None:
            f += ["prog"] * bool(e.get("prog")) + ["casse"] * bool(e.get("casse")) + ["tiers3"] * int(a[0] < 70 <= b[0]) + ["surface"] * int(M.dans_surface(*b) and not M.dans_surface(*a))
        f += ["sortie"] * int(a[0] < 35) + ["retrait"] * (Q.get("retrait") == "oui") + ["cpa", "cpa_" + str(Q.get("cpa"))] * bool(Q.get("cpa")) + [c for c in ("premier_contact", "second_ballon") if c in Q]
        f += ["transition"] * (e["actif"] and any(u <= e["t"] <= v and s is q for u, v, q in trans))
        T = [t for t in x.tirs[e["equipe"]] if t["seq"] is s and s and t["t"] > e["t"] and e["actif"]]
        f += ["seqtir"] * bool(T)
        if T and e["type"] in ("passe", "centre") and e["resultat"] == "reussi" and e["destinataire"] == T[0]["joueur"] and T[0]["t"] - (e["t_fin"] or e["t"]) < 10:
            f += ["cle"] + ["decisive"] * (T[0]["resultat"] == "but")
        ajoute(e["equipe"], e["joueur"], e["t"], f, a, b, d=e["destinataire"] or None, xt=e["gain"], xp=e["xp"], xg=e["xg"], vaep=e["vaep"], val=e["val"], pack=e.get("pack"))
        if e["type"] == "passe" and e["resultat"] == "reussi" and b is not None and e["destinataire"]:
            ajoute(e["equipe"], e["destinataire"], e["t_fin"] or e["t"], ["reception", "touche"], b)
    for q in EQ:
        for p in x.pertes[q]:
            i = x.instant(p["t"])
            k = next((k for k in range(max(0, (i or 0) - 4), (i or 0) + 4) if i is not None and k < len(x.t) and np.isfinite(x.ball[k, 0])), None)
            if k is not None:
                b = x.oriente(q, k, x.ball[k])
                if not any("perte" in e["f"] and e["e"] == q and abs(e["t"] - p["t"]) < 1.5 for e in E):
                    ajoute(q, "", p["t"], ["perte"], b)
                ajoute(AUTRE[q], "", p["prise"], ["gain"], np.array([M.X, M.Y]) - b)
        for c in x.C[q] if hasattr(x, "C") else []:
            if "resultat" in c and c.get("type") != "conduite":
                ajoute(q, c["joueur"], c["t"], ["conduite", "reussi"] + ["prog"] * bool(c["prog"]), c["A"], c["B"], xt=c["gain"])
    for e in E:
        if "perte" in e["f"]:
            e["danger"] = round(float(M.danger_perte(*e["a"])), 4)
    for p in x.pressions:
        cp = any(q["prise"] <= p["debut"] <= q["prise"] + 5 for q in x.pertes[p["equipe"]])
        ajoute(p["equipe"], p["joueur"], p["debut"], ["pression", "def"] + ["contrepression"] * cp + ["reussi"] * p["succes"], p["lieu"])
    noms = {"runs_in_behind": "dans le dos", "overlapping_runs": "dédoublement extérieur", "underlapping_runs": "dédoublement intérieur", "support_runs": "vers le ballon"}
    for c in getattr(x, "courses", []):
        g = next((v for k, v in noms.items() if k in c["types"]), {"vertical_runs": "verticale", "diagonal_runs": "diagonale", "horizontal_runs": "horizontale", "checking_runs": "décrochage"}[c["types"][0]])
        ajoute(c["equipe"], c["joueur"], c["debut"], ["course"], c["depart"], c["arrivee"], genre=g)
    for (e, j), F in x.F.items():
        for cle, f in (("lieux_acc", "acceleration"), ("lieux_dec", "deceleration")):
            for t, q in F[cle]:
                i = x.instant(t)
                ajoute(e, j, t, [f], x.oriente(e, i, q))
        for s in F["sprints"]:
            i = x.instant(s["debut"])
            u, v = (x.oriente(e, i, np.asarray(s[k])) for k in ("depart", "arrivee"))
            ajoute(e, j, s["debut"], ["sprint"] + ["repli"] * int(x.poss[i] == AUTRE[e] and v[0] < u[0] - 5), u, v)
    # positions à 5 images par seconde au plus, en décimètres, repère « nous attaquons à droite »
    pas = max(1, int(round(.2 / x.dt))) if x.dt else 1
    I = list(range(0, len(x.t), pas))
    pos, vit, rapide, fant, ecart = {}, {}, {}, {}, {}
    for e in EQ:
        for k, j in enumerate(x.J[e]):
            L = np.array([x.oriente("nous", i, x.P[e][i, k]) for i in I]) if I else np.zeros((0, 2))
            c = f"{e}:{j}"
            pos[c] = [None if not np.isfinite(q[0]) else [int(round(10 * v)) for v in q] for q in L]
            v = np.hypot(*x.V[e][I, k].T) * 3.6 if I else np.zeros(0)
            vit[c] = [None if not np.isfinite(q) else round(float(q), 1) for q in v]
            r = getattr(x, "ref", {}).get((e, j))
            if r is not None:
                fant[c] = [None if not np.isfinite(r[i, 0]) else [int(round(10 * q)) for q in x.oriente("nous", i, r[i])] for i in I]
                ecart[c] = [None if not np.isfinite(r[i, 0]) else round(float(np.hypot(*(x.P[e][i, k] - r[i]))), 1) for i in I]
    S = {k: {e: v for e, v in s.items()} for k, s in x.series.items() if k != "systeme"}
    for cle, f, champ in (("xg_cumule", "tir", "xg"), ("xg_transition", "tir", "xg"), ("xt_cumule", "touche", "xt"), ("valeur_cumulee", "touche", "val"), ("passes_cumulees", "passe", None)):
        S[cle] = {"ev": f, "p": champ, "et": "transition" if cle == "xg_transition" else "reussi" if cle == "passes_cumulees" else None}
    N = {}
    for e in EQ:
        n = Counter()
        w = Counter()
        for k, F in x.F.items():
            if k[0] == e:
                for t, d in F["cumul"]:
                    for a, b, q in zip((t // 30).astype(int), d, np.diff(t, prepend=t[0])):
                        n[int(a)] += b
                        w[int(a)] += q
        N[e] = [(30 * a + 15, round(60 * n[a] / w[a], 1)) for a in sorted(n) if w[a] > 5]
    S["physique"] = N
    S["regret"] = {e: [(d["t"], round(d["regret"], 4), d["joueur"]) for d in x.D if d["equipe"] == e] for e in EQ}
    grilles = {"nx": 35, "ny": 22, "xt": np.round(_t(M.xt(*M.mailles(35, 22).T)), 4).tolist()}
    if x.pc:
        grilles["controle"] = {e: np.round(100 * _t(x.carte[e]), 0).tolist() for e in EQ}
        grilles["pc_t"] = [t for t, _ in x.pc]
        grilles["pc"] = [base64.b64encode(np.round(255 * _t(c)).astype(np.uint8).tobytes()).decode() for _, c in x.pc]
        for e in EQ:
            v = [(c if e == "nous" else (1 - c)[::-1]) for t, c in x.pc if x.poss[x.instant(t)] == AUTRE[e]]
            if len(v) >= 5:
                grilles.setdefault("vulnerable", {})[e] = np.round(100 - 100 * _t(np.mean(v, 0)), 0).tolist()
    L, Zs, U, Re, En = {e: np.zeros(770) for e in EQ}, {e: np.zeros((3, 5)) for e in EQ}, 0, defaultdict(list), defaultdict(list)
    G = M.mailles(35, 22)
    for i in x.ech(1.):
        P_ = {e: x.cadre(e, i, "nous")[0] for e in EQ}
        if min(len(p) for p in P_.values()) < x.r["joueurs_mini"]:
            continue
        U += 1
        for e in EQ:
            o = P_[AUTRE[e]] if e == "nous" else np.array([M.X, M.Y]) - P_[AUTRE[e]]
            m = P_[e] if e == "nous" else np.array([M.X, M.Y]) - P_[e]
            L[e] += np.hypot(G[:, None, 0] - o[:, 0], G[:, None, 1] - o[:, 1]).min(1)
            for p, s in [(p, 1) for p in m] + [(p, -1) for p in o]:
                Zs[e][min(2, int(p[0] // 35)), M.couloir(p[1])] += s
            if x.poss[i] == e:
                _, _, na = x.cadre(e, i)
                g = M.lignes(o[:, 0])
                b = x.oriente(e, i, x.ball[i]) if np.isfinite(x.ball[i, 0]) else None
                for p, n in zip(m, na):
                    if g and g["hauteurs"][0] + 1 < p[0] < g["hauteurs"][-1] - 1:
                        En[e].append([n, round(float(p[0]), 1), round(float(p[1]), 1), round(float(x.t[i]), 1)])
                    if b is not None and b[0] > 52.5 and p[0] < b[0] - 1:
                        Re[e].append([n, round(float(p[0]), 1), round(float(p[1]), 1), round(float(x.t[i]), 1)])
    if U >= 5:
        grilles["libre"] = {e: np.round(_t(L[e]) / U, 1).tolist() for e in EQ}
        grilles["sup"] = {e: np.round(Zs[e] / U, 2).tolist() for e in EQ}
    mes = defaultdict(dict)
    for o in x.out:
        if o["joueur"] and isinstance(o["valeur"], (int, float)):
            mes[o["cle"]][f"{o['equipe']}:{o['joueur']}"] = o["valeur"]
    lig = []
    for i in I:
        q = []
        for e in EQ:
            p, _, na = x.cadre(e, i, "nous")
            g = M.lignes(p[:, 0]) if len(p) >= x.r["joueurs_mini"] else None
            q.append([[x.J[e].index(na[k]) for k in sorted(c, key=lambda k: p[k, 1])] for c in g["groupes"]] if g else [])
        lig.append(q)
    bandes = {"systeme": {e: v for e, v in x.series.get("systeme", {}).items()}, "possessions": [(p["debut"], p["fin"], p["equipe"]) for p in x.po], "score": getattr(x, "etats", [])}
    aller = {"perte": [[round(p["t"], 1), q] for q in EQ for p in x.pertes[q]], "cpa": [[e["t"], e["equipe"]] for e in x.ev if e["Q"].get("cpa")]}
    st.couleurs(x.m)
    return {"titre": x.m.get("titre", ""), "qui": {k: v[1] for k, v in st.noms(x.m).items()}, "eq": {e: x.m["equipes"][e]["nom"] for e in EQ}, "coul": st.COUL if isinstance(st.COUL, dict) else {"nous": "#c8372d", "adverse": "#2a78d6"}, "joueurs": [[e, j, r] for e, j, r in x.liste], "J": x.J, "E": E, "t": [round(float(x.t[i]), 2) for i in I],
            "poss": [{"nous": 1, "adverse": 2}.get(x.poss[i], 0) for i in I], "pos": pos, "vit": vit, "fant": fant, "ecart": ecart, "ball": [None if not np.isfinite(x.ball[i, 0]) else [int(round(10 * q)) for q in x.oriente("nous", i, x.ball[i])] for i in I], "lig": lig, "S": S, "G": grilles, "R": dict(Re), "N": dict(En),
            "D": [dict(d, options=[dict(o, p=round(o["p"], 3), valeur=round(o["valeur"], 4), gain=round(o["gain"], 4), danger=round(o["danger"], 4)) for o in d["options"]]) for d in x.D], "M": mes, "bandes": bandes, "aller": aller, "moments": [[m["t"], m["type"], m["detail"]] for m in x.moments],
            "recup": {e: [[round(p["t"]), round(p["reprise"] - p["t"], 1)] for p in x.pertes[e] if p["reprise"]] for e in EQ}, "groupes": {e: {r["noms"][i]: k for k, c in enumerate(r["r"]["communautes"]) for i in c} for e, r in x.R.items()}}


CSS = """:root{--encre:#1b2330;--gris:#5c6675;--trait:#dfe3e8;--fond:#f6f7f9}*{box-sizing:border-box}body{margin:0;font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--encre);background:var(--fond)}
header{padding:18px 20px 10px}h1{font-size:21px;margin:0}header p{margin:4px 0 0;color:var(--gris)}.barre{display:flex;flex-wrap:wrap;gap:10px;padding:0 20px 12px;align-items:end}.barre label{font-size:12px;color:var(--gris);display:grid;gap:3px}
select,button,input{font:inherit;padding:7px 9px;border:1px solid #c5ccd5;border-radius:6px;background:#fff;color:var(--encre);max-width:100%}button{cursor:pointer}:focus-visible{outline:2px solid #1b5fb8;outline-offset:2px}
main{padding:0 20px 24px;display:grid;gap:14px}.fig{background:#fff;border:1px solid var(--trait);border-radius:8px;padding:14px}.fig h2{font-size:16px;margin:0 0 2px}.fig p{margin:0 0 8px;color:var(--gris);font-size:13px}.duo{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:14px}
[hidden]{display:none!important}.seul{max-width:820px}svg{width:100%;height:auto;display:block}svg text{font-family:inherit}.vide{padding:26px;color:var(--gris);text-align:center;border:1px dashed #c5ccd5;border-radius:6px}.cmd{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:10px 0 0}.cmd input[type=range]{flex:1 1 220px;padding:0}.cmd label{display:flex;gap:5px;align-items:center;font-size:14px}
.leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:13px;color:var(--gris)}.leg i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px;vertical-align:-1px}#bulle{position:fixed;pointer-events:none;background:#1b2330;color:#fff;font-size:13px;padding:5px 8px;border-radius:5px;display:none;max-width:260px;z-index:9}table{border-collapse:collapse;width:100%;font-size:12px}th,td{text-align:left;padding:3px 6px;border-bottom:1px solid var(--trait);vertical-align:top}td.v{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}"""


def _page(corps, D, script):
    js = (RACINE / "modeles/explorateur.js").read_text(encoding="utf-8")
    V = {k: {"fam": f, "nom": n, "type": t, **r} for k, (f, n, t, r) in VUES.items()}
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"), default=lambda q: q.tolist() if hasattr(q, "tolist") else str(q)).replace("</", "<\\/")
    return f"<!doctype html><html lang=fr><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{html.escape(D['titre'] or 'Analyse')}</title><style>{CSS}</style><body>{corps}<div id=bulle role=status></div><script>const D={j(D)},VUES={j(V)};\n{js}\n{script}</script></body></html>"


def _match(d):
    import analytique
    x = analytique.Match(d).tout()
    import metriques
    x.annotees(metriques.lire())
    return x


def rejeu(d, x=None):
    import metriques
    D = donnees(x or _match(d))
    D["noms"] = {k: l["nom"] for k, l in metriques.lire().items() if k in D["M"]}
    c = f"<header><h1>{html.escape(D['titre'] or 'Explorateur')}</h1><p>Sur les cartes, chaque équipe attaque vers la droite. Dans le rejeu, c'est {html.escape(D['eq']['nous'])} qui attaque vers la droite. Positions estimées par la vidéo ; le ballon est reconstruit à partir des actions codées. Modèles appris sur des adultes professionnels, non vérifiés à notre niveau (source : StatsBomb Open Data, usage non commercial).</p></header><div class=barre id=barre></div><main id=vue></main>"
    (d / "rejeu.html").write_text(_page(c, D, "explorer()"), encoding="utf-8")
    print(f"Écrit : {d / 'rejeu.html'} ({len(VUES)} vues, {(d / 'rejeu.html').stat().st_size / 1e6:.1f} Mo)")


def rapport(d):
    import analytique
    import metriques
    x = _match(d)
    D, dico = donnees(x), metriques.lire()
    D["noms"] = {k: l["nom"] for k, l in dico.items() if k in D["M"]}
    val = defaultdict(dict)
    for o in x.out:
        val[o["cle"], o["joueur"] and (o["equipe"], o["joueur"])][o["equipe"]] = o
    f = lambda o, l: analytique.lisible(o["valeur"], l["unite"]) if o else "non mesurable"
    corps = [f"<header><h1>{html.escape(D['titre'] or 'Analyse avancée')}</h1><p>Analyse avancée. {len(x.t) * x.dt / 60:.1f} min de positions, {len(x.ev)} actions codées. Les modèles (xG, xT, xPass) ont été appris sur des adultes professionnels : ils comparent, ils ne jugent pas. Source : StatsBomb Open Data, usage non commercial.</p></header><main>"]
    corps.append("<div id=figs class=duo></div>")
    mods = defaultdict(list)
    for c, l in dico.items():
        if (c, "") in val:
            mods[l["module"]].append((c, l))
    for m, L in mods.items():
        corps.append(f"<section class=fig><h2>{html.escape(m)}</h2><table><tr><th>Mesure<th>{html.escape(D['eq']['nous'])}<th>{html.escape(D['eq']['adverse'])}<th>Nature<th>Cas<th>À savoir</tr>" + "".join(
            f"<tr><td>{html.escape(l['nom'])}<td class=v>{html.escape(f(val[c, ''].get('nous'), l))}<td class=v>{html.escape(f(val[c, ''].get('adverse'), l))}<td>{html.escape(metriques.NATURES[o['nature']])}<td class=v>{' / '.join(str(q['n']) for q in val[c, ''].values() if q['n'] is not None)}<td>{html.escape(o['note'])}</tr>"
            for c, l in L for o in [next(iter(val[c, ""].values()))]) + "</table></section>")
    for e, j, r in x.liste:
        L = [(l, val[c, (e, j)][e]) for c, l in dico.items() if (c, (e, j)) in val]
        corps.append(f"<section class=fig style='break-before:page'><h2>{html.escape(D['eq'][e])} · {html.escape(j)}{' · ' + html.escape(r) if r else ''}</h2><div style='columns:2;column-gap:18px'><table><tr><th>Mesure<th>Valeur<th>Nature<th>Cas</tr>" + "".join(f"<tr style='break-inside:avoid'><td>{html.escape(l['nom'])}<td class=v>{html.escape(f(o, l))}<td>{html.escape(metriques.NATURES[o['nature']])}<td class=v>{'' if o['n'] is None else o['n']}</tr>" for l, o in L) + "</table></div></section>")
    corps.append("</main>")
    h = d / "analytique.html"
    h.write_text(_page("".join(corps), D, f"rapport({json.dumps(RAPPORT)})").replace("</style>", "@page{size:A4;margin:11mm}@media print{body{background:#fff}.fig{break-inside:auto;border:0;padding:4px 0}#figs{grid-template-columns:1fr 1fr;gap:6px}#figs .fig{break-inside:avoid}table{font-size:10.5px}main,header{padding:0}td.v{white-space:normal}}</style>", 1), encoding="utf-8")
    c = Path("/opt/pw-browsers/chromium")
    import shutil
    ch = next((str(p) for p in (c, "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if Path(p).exists()), None) or shutil.which("google-chrome") or shutil.which("chromium")
    if ch:
        subprocess.run([ch, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=15000", f"--print-to-pdf={(d / 'analytique.pdf').resolve()}", h.resolve().as_uri()], check=True, capture_output=True, timeout=300)
    print("Écrit : analytique.html" + (", analytique.pdf" if ch else " (navigateur absent : ouvrir la page et imprimer en PDF)"))
