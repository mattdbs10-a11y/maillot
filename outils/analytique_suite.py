"""Suite des mesures de outils/analytique.py : conduites, sorties de pression, transitions détaillées, temps, défense, profils.

Chaque fonction reçoit un Match déjà calculé et n'écrit que par x.note() ou x.part().
"""
import math
from collections import Counter, defaultdict

import numpy as np

import moteur as M

EQ = ("nous", "adverse")
AUTRE = {"nous": "adverse", "adverse": "nous"}
moy = lambda v: float(np.mean(v)) if len(v) else None


def ballon(x, e, i):
    return x.oriente(e, i, x.ball[i]) if i is not None and np.isfinite(x.ball[i, 0]) else None


def conduites(x):
    """Conduites codées, sinon reconstruites : le porteur suivi se déplace d'au moins 5 m entre réception et action suivante."""
    x.C = {e: [c for c in x.E[e] if c["type"] == "conduite" and c["A"] is not None and c["B"] is not None] for e in EQ}
    codees = any(x.C.values())
    if not codees:
        i = 0
        while i < len(x.t):
            k, j = x.porteur[i], i
            while j + 1 < len(x.t) and x.porteur[j + 1] == k:
                j += 1
            if k and x.t[j] - x.t[i] >= .5:
                e = k[0]
                A, B = ballon(x, e, i), ballon(x, e, j)
                if np.hypot(*(B - A)) >= 5:
                    Q, _, _ = x.cadre(AUTRE[e], i, e)
                    adv = Q if len(Q) >= x.r["joueurs_mini"] else None
                    x.C[e].append(dict(equipe=e, joueur=k[1], t=float(x.t[i]), t_fin=float(x.t[j]), A=A, B=B, resultat="reussi", adv=adv, prog=M.progressif(A, B), casse=M.lignes_cassees(A, B, adv) if adv is not None else None, gain=float(M.xt(*B) - M.xt(*A))))
            i = j + 1
    nat = "calculee" if codees else "estimee"
    nt = "" if codees else "conduites reconstruites par le suivi du porteur, 5 m au moins"
    if not (codees or x.couverture_ballon > .1):
        return
    for e, j in [(e, "") for e in EQ] + [(a, b) for a, b, _ in x.liste]:
        if not x.passes[e] or (j and (e, j) not in x.pos and not codees):
            continue
        Z = [c for c in x.C[e] if (not j or c["joueur"] == j) and c["resultat"] == "reussi"]
        x.note("progressive_carries", e, sum(c["prog"] for c in Z), nat, len(Z), j, nt)
        x.note("carry_distance", e, float(sum(np.hypot(*(c["B"] - c["A"])) for c in Z)), nat, len(Z), j, nt)
        if Z:
            x.note("carry_speed", e, moy([np.hypot(*(c["B"] - c["A"])) / max((c["t_fin"] or c["t"]) - c["t"], .5) * 3.6 for c in Z]), nat, len(Z), j, nt)
            L = [c for c in Z if c["casse"] is not None]
            if L:
                x.note("line_breaking_carries", e, sum(c["casse"] > 0 for c in L), "estimee", len(L), j, nt)
            x.note("carry_xt", e, float(sum(c["gain"] or 0 for c in Z)), "modele", len(Z), j, nt)
        if not j:
            x.note("progressive_carries_allowed", AUTRE[e], sum(c["prog"] for c in Z), nat, len(Z), note=nt)


def possession(x):
    for e in EQ:
        S = [s for s in x.sequences if s["equipe"] == e]
        if not S:
            continue
        fin = x.sequences[-1]["fin"]
        c = [s for s in S if s["fin"] - s["debut"] >= 5 or s["fin"] < fin]
        x.part("possession_retention_rate", e, sum(s["fin"] - s["debut"] >= 5 for s in c), len(c), note="")
        p = [s for s in S if s["fin"] < fin]
        x.part("possession_loss_rate", e, sum(not any(a["type"] == "tir" for a in s["actions"]) and next((q["equipe"] for q in x.sequences[s["i"] + 1:] if q["equipe"] != "aucune"), None) == AUTRE[e] for s in p), len(p))
        B = [s for s in S if s["actions"] and s["actions"][0]["A"] is not None and s["actions"][0]["A"][0] < M.X / 3]
        haut = lambda s: max([(a["B"] if a["B"] is not None and a["resultat"] == "reussi" else a["A"])[0] for a in s["actions"] if a["A"] is not None], default=0)
        ok = sum(haut(s) >= M.X / 2 for s in B)
        x.part("build_up_success_rate", e, ok, len(B))
        x.part("build_up_failure_rate", e, len(B) - ok, len(B))
        A = [s for s in S if haut(s) >= 2 * M.X / 3]
        if A and x.tirs[e]:
            x.note("xg_per_attack", e, sum(t["xg"] or 0 for t in x.tirs[e]) / len(A), "modele", len(A), note="par possession entrée dans le dernier tiers")
        D = []
        for p in x.locp[e]:
            i, k = x.instant(p["t"]), x.instant(p["t_fin"] or p["t"])
            if p["resultat"] == "reussi" and i is not None and k is not None and k > i:
                D.append(np.nanmean(np.hypot(*(x.P[AUTRE[e]][k] - x.P[AUTRE[e]][i]).T)))
        D = [d for d in D if np.isfinite(d)]
        if len(D) >= 5:
            x.note("defender_displacement", e, moy(D), "estimee", len(D), note="déplacement moyen d'un adversaire pendant une passe, en mètres")
        h = [s["ligne_basse"] for s in x.S[AUTRE[e], "sans"] if "ligne_basse" in s]
        if len(h) >= 10:
            x.note("defensive_line_disruption", e, float(np.std(h)), "estimee", len(h), note="variation (écart-type) de la hauteur de la dernière ligne adverse pendant nos possessions, en mètres")
        r = []
        for i in x.ech(.5):
            b = ballon(x, e, i)
            P, _, _ = x.cadre(e, i)
            if b is not None and x.poss[i] == AUTRE[e] and len(P) >= x.r["joueurs_mini"]:
                r.append((P[:, 0] > b[0]).sum())
        if len(r) >= 10:
            x.note("rest_attack", e, moy(r), "estimee", len(r), note="joueurs restés devant le ballon quand l'adversaire l'a")


def pression(x):
    for e in EQ:
        o = AUTRE[e]
        Z = [p for p in x.pressions if p["equipe"] == e]
        if Z:
            garde = [p for p in Z if not p["succes"]]
            x.part("press_escape_rate", o, len(garde), len(Z), "estimee", note="")
            x.part("press_resistance_allowed", e, len(garde), len(Z), "estimee", note="")
            suite = []
            for p in Z:
                a = next((q for q in x.passes[o] if q["joueur"] == p["cible"][1] and p["debut"] <= q["t"] <= p["fin"] + 1.5), None)
                if a and a["A"] is not None and a["B"] is not None:
                    suite.append(a)
            x.note("forced_backward_passes", e, sum(a["B"][0] < a["A"][0] - 2 for a in suite), "estimee", len(suite), note="passes en arrière pendant la pression ou dans la seconde et demie : la pression précède, elle ne prouve pas la cause")
            x.note("pressing_bypassed", e, sum(a["resultat"] == "reussi" and a["B"][0] > a["A"][0] + 2 for a in suite), "estimee", len(suite), note="passes réussies vers l'avant sous pression")
            x.note("forced_errors", e, sum(a["resultat"] == "rate" for a in suite), "estimee", len(suite), note="passes ratées sous pression")
            T = Counter()
            for p in Z:
                a = next((q for q in reversed(x.passes[o]) if q["resultat"] == "reussi" and q["destinataire"] == p["cible"][1] and -.5 <= p["debut"] - (q["t_fin"] or q["t"]) <= 3 and q["A"] is not None and q["B"] is not None), None)
                if a:
                    d = a["B"] - a["A"]
                    T["passe longue" if np.hypot(*d) >= 25 else "passe arrière" if d[0] < -2 else "passe avant" if d[0] > 2 else "passe latérale"] += 1
            if T:
                x.note("pressing_triggers", e, " ; ".join(f"{a} ({b})" for a, b in T.most_common()), "estimee", sum(T.values()), note="passe reçue dans les 3 s avant la pression : situation qui précède, pas déclencheur prouvé")
            g = defaultdict(list)
            for p in Z:
                g[p["cible"]].append(p["debut"])
            d = [b - a for v in g.values() for a, b in zip(sorted(v), sorted(v)[1:]) if b - a <= 3]
            if d:
                x.note("pressing_synchronisation", e, moy(d), "estimee", len(d), note="secondes entre le premier et le second presseur")
            an = []
            for p in Z:
                i = x.instant(p["debut"])
                j = x.J[e].index(p["joueur"])
                b, q = x.ball[i], x.P[e][i, j]
                but = np.array([0 if x.renv[o][i] else M.X, M.Y / 2])  # le but que le porteur attaque
                u, v = q - b, but - b
                an.append(math.degrees(math.acos(np.clip(u @ v / max(np.hypot(*u) * np.hypot(*v), 1e-6), -1, 1))))
            x.note("pressing_angle", e, moy(an), "estimee", len(an), note="0° : presse en face, entre le ballon et le but ; 180° : presse dans le dos")
        # lignes de passe fermées
        f, ind = [], defaultdict(list)
        for i in x.ech(1.):
            b = ballon(x, o, i)
            if b is None or x.poss[i] != o or x.porteur[i] is None:
                continue
            A, _, na = x.cadre(o, i)
            D, _, _ = x.cadre(e, i, o)
            if min(len(A), len(D)) < x.r["joueurs_mini"]:
                continue
            for q, n in zip(A, na):
                L = np.hypot(*(q - b))
                if n == x.porteur[i][1] or not 3 < L <= 35:
                    continue
                s = np.clip(((D - b) @ (q - b)) / L ** 2, 0, 1)
                ferme = bool((np.hypot(*(D - (b + s[:, None] * (q - b))).T)[s > .02] < 1.5).any())
                f.append(ferme)
                ind[n].append(not ferme)
        if len(f) >= 30:
            x.note("passing_lane_denial", e, 100 * moy(f), "estimee", len(f), note="part des lignes de passe au sol de 35 m ou moins coupées par un joueur à moins de 1,5 m")
            for n, v in ind.items():
                if len(v) >= 10 and any(q[:2] == (o, n) for q in x.liste):
                    x.note("passing_lane_availability", o, 100 * moy(v), "estimee", len(v), n, "part du temps où la ligne ballon-joueur est ouverte")
        # couverture et exposition
        c, ex = [], []
        for i in x.ech(.5):
            b = ballon(x, e, i)
            P, _, _ = x.cadre(e, i)
            Q, _, _ = x.cadre(o, i, e)
            if b is not None and x.poss[i] == o and min(len(P), len(Q)) >= x.r["joueurs_mini"]:
                ex.append((Q[:, 0] < b[0]).sum() >= (P[:, 0] < b[0]).sum())
        if len(ex) >= 10:
            x.note("defensive_exposure", e, 100 * moy(ex), "estimee", len(ex), note="part du temps où il y a au moins autant d'adversaires que de défenseurs entre le ballon et notre but")
        if x.pc:
            G = x.G[::-1] if e == "adverse" else x.G
            w = M.xt(M.X - G[:, 0], M.Y - G[:, 1])
            v = [((k if e == "nous" else 1 - k) * w).sum() / w.sum() for (t, k) in x.pc if x.poss[x.instant(t)] == o]
            if len(v) >= 5:
                x.note("defensive_coverage", e, 100 * moy(v), "modele", len(v), note="contrôle de notre zone dangereuse, ballon à l'adversaire")
                x.note("defensive_vulnerability", e, 100 - 100 * moy(v), "modele", len(v), note="part de notre zone dangereuse contrôlée par l'adversaire ; gardien non compté s'il n'est pas suivi")


def transitions(x):
    F = x.r["fenetre_contre_attaque_s"]
    for e in EQ:
        L, o = x.pertes[e], AUTRE[e]
        if not L:
            continue
        z, r = defaultdict(list), defaultdict(list)
        for p in L:
            T = [a for a in p["seq"]["actions"] if a["t"] <= p["prise"] + F and a["A"] is not None]
            bouts = [(a["t_fin"] or a["t"], a["B"] if a["B"] is not None and a["resultat"] == "reussi" else a["A"], a) for a in T]
            for cle, ok in (("time_to_shot", lambda q, a: a["type"] == "tir"), ("time_to_box_entry", lambda q, a: M.dans_surface(*q)), ("time_to_final_third_entry", lambda q, a: q[0] >= 2 * M.X / 3)):
                t = next((t for t, q, a in bouts if ok(q, a)), None)
                if t:
                    z[cle].append(t - p["prise"])
            if T:
                haut = max(bouts, key=lambda b: b[1][0])
                if haut[1][0] >= max(2 * M.X / 3, T[0]["A"][0] + 20):
                    z["ca"].append(any(a["type"] == "tir" or (a["B"] is not None and a["resultat"] == "reussi" and M.dans_surface(*a["B"])) for a in T))
                    d = float(haut[1][0] - T[0]["A"][0])
                    z["counterattack_distance"].append(d)
                    z["counterattack_duration"].append(haut[0] - p["prise"])
                    z["counterattack_speed"].append(d / max(haut[0] - p["prise"], .5))
                z["prog"].append(sum(bool(a.get("prog")) and a["resultat"] == "reussi" for a in T))
                z["xt"].append(sum(a["gain"] or 0 for a in T))
            i = x.instant(p["prise"])
            k = next((k for k in range(i, min(i + int(2 / x.dt), len(x.t))) if x.porteur[k] and x.porteur[k][0] == o), None) if i is not None and x.dt else None
            if k is not None:
                b = ballon(x, o, k)
                A, _, na = x.cadre(o, k)
                D, _, _ = x.cadre(e, k, o)
                if min(len(A), len(D)) >= x.r["joueurs_mini"]:
                    z["devant"].append((A[:, 0] > b[0] + 1).sum())
                    z["num"].append((A[:, 0] > b[0] + 1).sum() - (D[:, 0] > b[0] + 1).sum())
                    s = [q for q, n in enumerate(na) if n != x.porteur[k][1]]
                    z["opt"].append(sum(q["avance"] > 2 and q["p"] >= x.r["option_probabilite"] for q in M.options_de_passe(b, A[s], D)))
            # réaction de l'équipe qui a perdu
            i = x.instant(p["t"])
            if i is None:
                continue
            P5 = [q for q in x.pressions if q["equipe"] == e and p["prise"] <= q["debut"] <= p["prise"] + 5]
            r["intens"].append(len(P5))
            if P5:
                r["succes"].append(bool(p["reprise"]) and p["reprise"] - p["t"] <= 5)
            for k in range(i, len(x.t)):
                if x.poss[k] == e or x.t[k] - x.t[i] > 20:
                    break
                b = ballon(x, e, k)
                if b is not None and np.nansum(np.where(np.isfinite(x.P[e][k, :, 0]), [x.oriente(e, k, q)[0] < b[0] for q in x.P[e][k]], 0)) >= 7:
                    r["reorg"].append(float(x.t[k] - x.t[i]))
                    break
        g = lambda cle, eq, v, nat="calculee", nt="": x.note(cle, eq, moy(v), nat, len(v), note=nt) if v else None
        x.part("counterattack_success_rate", o, sum(z["ca"]), len(z["ca"]), note="")
        for c in ("counterattack_speed", "counterattack_duration", "counterattack_distance", "time_to_shot", "time_to_box_entry", "time_to_final_third_entry"):
            g(c, o, z[c], nt="possessions concernées seulement")
        g("forward_options_after_recovery", o, z["opt"], "modele", "partenaires atteignables vers l'avant dès la récupération")
        g("players_ahead_of_ball_at_recovery", o, z["devant"], "estimee")
        g("numerical_superiority_after_recovery", o, z["num"], "estimee", "nous moins eux devant le ballon, gardien non compté")
        g("progressive_actions_after_recovery", o, z["prog"])
        g("transition_efficiency", o, z["xt"], "modele", "xT par récupération")
        x.part("counterpressing_success", e, sum(r["succes"]), len(r["succes"]), "estimee", note="")
        g("counterpressing_intensity", e, r["intens"], "estimee", "pressions dans les 5 s, par perte")
        g("time_to_reorganise", e, r["reorg"], "estimee", "sept joueurs derrière le ballon ; pertes où cela arrive en 20 s")


def physique(x):
    """Distances par phase et classement des sprints d'après la situation, jamais d'après une intention."""
    perte = {e: [(p["t"], p["reprise"]) for p in x.pertes[e]] for e in EQ}
    dans = lambda t, L, w, borne: any(a <= t <= min(a + w, (b or 1e9) if borne else 1e9) for a, b in L)
    tot = defaultdict(Counter)
    for (e, j), f in x.F.items():
        N = tot[e, j]
        for t, d in f["cumul"]:
            o = AUTRE[e]
            for a, b in perte[e]:
                m = (t >= a) & (t <= min(a + 15, b or 1e9))
                N["defensive_transition_distance"] += float(d[m].sum())
                N["counterpressing_distance"] += float(d[m & (t <= a + 5)].sum())
            for p in x.pertes[o]:
                m = (t >= p["prise"]) & (t <= min(p["prise"] + 15, p["seq"]["fin"]))
                N["offensive_transition_distance"] += float(d[m].sum())
        N["accelerations"], N["decelerations"] = f["accelerations"], f["decelerations"]
        sp = sorted(f["sprints"], key=lambda s: s["debut"])
        N["repeated_sprint_efforts"] = sum(b["debut"] - a["fin"] <= 30 and c["debut"] - b["fin"] <= 30 for a, b, c in zip(sp, sp[1:], sp[2:]))
        if len(sp) > 1:
            x.note("sprint_recovery_time", e, float(np.median([b["debut"] - a["fin"] for a, b in zip(sp, sp[1:])])), "estimee", len(sp), j, "secondes, médiane entre deux sprints, sur le suivi continu")
        for s in sp:
            i = x.instant(s["debut"])
            u = [x.oriente(e, i, np.asarray(s[k])) for k in ("depart", "arrivee")]
            dx = u[1][0] - u[0][0]
            N["offensive_sprint"] += x.poss[i] == e
            N["defensive_sprint"] += x.poss[i] == AUTRE[e]
            cp = dans(s["debut"], perte[e], 5, True)
            pr = any((p["equipe"], p["joueur"]) == (e, j) and s["debut"] - .5 <= p["debut"] <= s["fin"] + 1 for p in x.pressions)
            N["counterpressing_sprint"] += cp and pr
            N["pressing_sprint"] += pr and not cp
            N["recovery_sprint"] += x.poss[i] == AUTRE[e] and dx < -5
            N["transition_sprint"] += dans(s["debut"], perte[e], 15, True) or dans(s["debut"], [(p["prise"], None) for p in x.pertes[AUTRE[e]]], 15, False)
            N["ball_carrying_sprint"] += x.porteur[i] == (e, j)
            T = next((c["types"] for c in getattr(x, "courses", []) if (c["equipe"], c["joueur"]) == (e, j) and c["debut"] <= s["fin"] and s["debut"] <= c["fin"]), [])
            N["depth_run_sprint"] += "runs_in_behind" in T
            N["overlap_sprint"] += "overlapping_runs" in T
            N["underlap_sprint"] += "underlapping_runs" in T
        v = np.hypot(*x.V[e][:, x.J[e].index(j)].T)
        for t0, xy in x.seg[e, j]:
            k = np.searchsorted(x.t, t0)
            w = v[k] * 3.6
            q = np.diff(np.concatenate([[0], (np.nan_to_num(w) >= x.r["course_kmh"]).astype(int), [0]]))
            for a, b in zip(np.flatnonzero(q == 1), np.flatnonzero(q == -1) - 1):
                if t0[b] - t0[a] >= 1 and x.poss[k[a]] == AUTRE[e]:
                    d = x.oriente(e, k[b], xy[b])[0] - x.oriente(e, k[a], xy[a])[0]
                    if d < -5:
                        N["recovery_runs"] += 1
                        N["recovery_run_distance"] += float(np.hypot(*np.diff(xy[a:b + 1], axis=0).T).sum())
        d = [(c["types"], float(np.hypot(*(np.array(c["arrivee"]) - c["depart"])))) for c in getattr(x, "courses", []) if (c["equipe"], c["joueur"]) == (e, j)]
        N["overlap_distance"], N["underlap_distance"] = (sum(b for a, b in d if q in a) for q in ("overlapping_runs", "underlapping_runs"))
        N["recovery_sprint_distance"] = sum(s["distance"] for s in sp if x.poss[x.instant(s["debut"])] == AUTRE[e] and x.oriente(e, x.instant(s["debut"]), np.asarray(s["arrivee"]))[0] < x.oriente(e, x.instant(s["debut"]), np.asarray(s["depart"]))[0] - 5)
        if f["duree"] >= x.m["regles"]["duree_min_s"]:
            _phases(x, e, j, f)
    cles = ("accelerations", "decelerations", "repeated_sprint_efforts", "offensive_transition_distance", "defensive_transition_distance", "counterpressing_distance", "recovery_run_distance", "recovery_sprint_distance", "recovery_runs", "offensive_sprint", "defensive_sprint", "pressing_sprint", "counterpressing_sprint",
            "recovery_sprint", "transition_sprint", "ball_carrying_sprint", "depth_run_sprint", "overlap_sprint", "underlap_sprint", "overlap_distance", "underlap_distance")
    for e in EQ:
        J = [k for k in tot if k[0] == e]
        for c in cles:
            for k in J:
                if x.F[k]["duree"] >= x.m["regles"]["duree_min_s"]:
                    x.note(c, e, tot[k][c], "estimee", None, k[1], "estimation par la vidéo")
            if J:
                x.note(c, e, sum(tot[k][c] for k in J), "estimee", len(J), note=f"{len(J)} joueurs mesurés sur {len(x.J[e])}")
        # baisse physique : premier et dernier quart d'heure suivis
        D = [(t, d) for k in J for t, d in x.F[k]["cumul"]]
        if D and max(t[-1] for t, _ in D) - min(t[0] for t, _ in D) >= 2700:
            a, b = min(t[0] for t, _ in D), max(t[-1] for t, _ in D)
            q = lambda u, v: 60 * sum(d[(t >= u) & (t < v)].sum() for t, d in D) / max(sum(np.diff(t, prepend=t[0])[(t >= u) & (t < v)].sum() for t, d in D), 1)
            x.note("physical_output_decline", e, 100 * (q(b - 900, b) / q(a, a + 900) - 1), "estimee", len(J), note="% de m/min entre les 15 premières et les 15 dernières minutes suivies ; le score et le jeu changent aussi cette valeur")


def _phases(x, e, j, f):
    N = Counter()
    for t, d in f["cumul"]:
        i = np.clip(np.searchsorted(x.t, t), 0, len(x.t) - 1)
        N["avec"] += float(d[x.poss[i] == e].sum())
        N["sans"] += float(d[x.poss[i] == AUTRE[e]].sum())
    x.note("in_possession_distance", e, N["avec"], "estimee", None, j)
    x.note("out_of_possession_distance", e, N["sans"], "estimee", None, j)


def temps(x):
    if not getattr(x, "fenetre", None):
        return
    w = x.fenetre * 60
    u = [t for t, _ in x.series["rolling_xt"]["nous"]]
    dans = lambda t, q: q - w < t <= q
    for e in EQ:
        o = AUTRE[e]
        for cle, src in (("rolling_xta", "rolling_xt"), ("rolling_xga", "rolling_xg")):
            x.series[cle][e] = x.series[src][o]
            x.note(cle, e, max(v for _, v in x.series[src][o]), "modele", len(u), note=f"maximum concédé sur {x.fenetre} min")
        n = lambda eq, q: sum(a["actif"] and a["A"] is not None and a["A"][0] >= 2 * M.X / 3 and dans(a["t"], q) for a in x.E[eq])
        v = [(q, 100 * n(e, q) / (n(e, q) + n(o, q))) for q in u if n(e, q) + n(o, q) >= 3]
        if v:
            x.series["rolling_field_tilt"][e] = [(q, round(p, 1)) for q, p in v]
            x.note("rolling_field_tilt", e, max(p for _, p in v), "calculee", len(v), note=f"maximum sur {x.fenetre} min, fenêtres d'au moins 3 actions dans les derniers tiers")
        z = []
        for q in u:
            P = sum(p["A"] is not None and p["A"][0] < .6 * M.X and dans(p["t"], q) for p in x.passes[o])
            D = sum(a["type"] in ("tacle", "interception", "faute", "duel") and a["A"] is not None and a["A"][0] > .4 * M.X and dans(a["t"], q) for a in x.E[e])
            if D:
                z.append((q, round(P / D, 1)))
        if z:
            x.series["rolling_ppda"][e] = z
            x.note("rolling_ppda", e, min(v for _, v in z), "calculee", len(z), note=f"minimum sur {x.fenetre} min, duels gagnés ou perdus codés par l'équipe")
    # avant et après un événement
    couv = x.m["evenements_couverts"]
    def compare(cles, instants, fen, dit):
        for e in EQ:
            d = []
            for t in instants.get(e, []):
                if any(a <= t - fen and t + fen <= b for a, b in couv):
                    s = lambda eq, u, v: sum(a["gain"] or 0 for a in x.E[eq] if u <= a["t"] < v)
                    d.append((s(e, t - fen, t) - s(AUTRE[e], t - fen, t), s(e, t, t + fen) - s(AUTRE[e], t, t + fen)))
            for cle, f in cles:
                if d:
                    x.note(cle, e, moy([f(q) for q in d]), "modele", len(d), note=dit)
    buts = {e: [t["t"] for q in EQ for t in x.tirs[q] if t["resultat"] == "but"] for e in EQ}
    compare([("pre_goal_behaviour", lambda q: q[0]), ("post_goal_behaviour", lambda q: q[1])], buts, 300, "xT gagné moins concédé dans les 5 min, tous buts confondus")
    for ty, cle in (("remplacement", "substitution_impact"), ("changement_tactique", "tactical_change_impact")):
        compare([(cle, lambda q: q[1] - q[0])], {e: [m["t"] for m in x.moments if m["type"] == ty and m["equipe"] == e] for e in EQ}, 600, "différence d'xT net entre les 10 min après et avant : une coïncidence, pas une preuve d'effet")
    r = x.R
    P = x.m["periodes"]
    for e in EQ:
        if len(P) > 1:
            z = []
            for p in P[:2]:
                Q = [q for q in x.passes[e] if q["resultat"] == "reussi" and q["destinataire"] and p["debut"] <= q["t"] < p["fin"]]
                N = sorted({q["joueur"] for q in Q} | {q["destinataire"] for q in Q})
                if len(Q) >= 30 and len(N) >= 5:
                    W = np.zeros((len(N), len(N)))
                    for q in Q:
                        W[N.index(q["joueur"]), N.index(q["destinataire"])] += 1
                    z.append(M.reseau(W))
            if len(z) == 2:
                x.note("passing_network_evolution", e, f"densité {z[0]['densite']:.2f} puis {z[1]['densite']:.2f} ; dépendance {z[0]['dependance']:.2f} puis {z[1]['dependance']:.2f}", "calculee", 2)


def joueurs(x):
    minutes = {tuple(k.split(":")): float(v) for k, v in x.m.get("minutes", {}).items()}
    tenu = {e: sum(p["fin"] - p["debut"] for p in x.po if p["equipe"] == e) for e in EQ}
    for e, j, role in x.liste:
        g = lambda cle, v, nat, n=None, nt="": x.note(cle, e, v, nat, n, j, nt)
        if (e, j) in minutes:
            g("minutes_played", minutes[e, j], "annotee")
        mine = [a for a in x.E[e] if a["joueur"] == j]
        P = [p for p in x.passes[e] if p["joueur"] == j]
        L = [p for p in x.locp[e] if p["joueur"] == j and p["type"] == "passe"]
        rec = [p for p in x.passes[e] if p["destinataire"] == j and p["resultat"] == "reussi" and p["B"] is not None]
        if L:
            n = Counter("avant" if p["B"][0] - p["A"][0] > 2 else "arrière" if p["B"][0] - p["A"][0] < -2 else "latérale" for p in L)
            g("pass_direction_distribution", " ; ".join(f"{a} {b}" for a, b in n.most_common()), "calculee", len(L))
            s = x.m["regles"]["passe_longue_m"]
            for cle, Z in (("long_pass_accuracy", [p for p in L if np.hypot(*(p["B"] - p["A"])) >= s]), ("short_pass_accuracy", [p for p in L if np.hypot(*(p["B"] - p["A"])) < s])):
                x.part(cle, e, sum(p["resultat"] == "reussi" for p in Z), sum(p["resultat"] != "non_visible" for p in Z), joueur=j)
        if mine:
            A = [a for a in mine if a["type"] in ("passe", "centre", "conduite", "dribble", "perte") and a["resultat"] != "non_visible"]
            x.part("ball_retention", e, sum(a["resultat"] == "reussi" for a in A), len(A), joueur=j)
            v = [a["val"] for a in mine if a["val"] is not None]
            S = sum(s["equipe"] == e for s in x.sequences)
            if v and S:
                g("offensive_contribution_per_possession", sum(v) / S, "modele", S, "valeur d'action divisée par les possessions de l'équipe")
        for q, cle, nt in (("one", "one_touch_passes", 1), ("two", "two_touch_passes", 2)):
            Z = [p for p in P if "touches" in p["Q"]]
            if Z:
                g(cle, sum(p["Q"]["touches"] == nt for p in Z), "annotee", len(Z))
        if "pied_faible" in x.cles_q:
            Z = [a for a in mine if "pied_faible" in a["Q"]]
            x.part("weak_foot_usage", e, sum(a["Q"]["pied_faible"] == "oui" for a in Z), len(Z), "annotee", j)
            x.part("strong_foot_usage", e, sum(a["Q"]["pied_faible"] == "non" for a in Z), len(Z), "annotee", j)
        if "orientation" in x.cles_q:
            Z = [a["Q"]["orientation"] for a in rec if "orientation" in a["Q"]]
            for v, cle in (("ouverte", "open_body_reception"), ("fermee", "closed_body_reception")):
                x.part(cle, e, Z.count(v), len(Z), "annotee", j)
        for q, cle in (("scans_avant", "scanning_before_reception"), ("scans_apres", "scanning_after_reception")):
            Z = [a["Q"][q] for a in rec if q in a["Q"]]
            if Z:
                g(cle, moy(Z), "annotee", len(Z), "regards comptés à la main, par réception")
        types = {a["type"] for a in x.ev}
        if "dribble" in types:
            D = [a for a in mine if a["type"] == "dribble"]
            g("dribble_attempts", len(D), "annotee")
            g("successful_dribbles", sum(a["resultat"] == "reussi" for a in D), "annotee", len(D))
            x.part("dribble_success", e, sum(a["resultat"] == "reussi" for a in D), sum(a["resultat"] != "non_visible" for a in D), "annotee", j)
        for t, cle in (("tacle", "tackles"), ("interception", "interceptions"), ("degagement", "clearances"), ("faute", "fouls_committed"), ("arret", "saves")):
            if t in types:
                g(cle, sum(a["type"] == t for a in mine), "annotee")
                if t == "tacle":
                    g("successful_tackles", sum(a["type"] == t and a["resultat"] == "gagne" for a in mine), "annotee")
                if t in ("tacle", "interception") and tenu[AUTRE[e]] >= 600 and sum(tenu.values()):
                    g({"tacle": "possession_adjusted_tackles", "interception": "possession_adjusted_interceptions"}[t], sum(a["type"] == t for a in mine) * .5 / (tenu[AUTRE[e]] / sum(tenu.values())), "calculee", None, "ramené à une possession adverse de 50 %")
        D = [d for d in x.ev if d["type"] == "duel" and ((d["equipe"], d["joueur"]) == (e, j) or (d["equipe"] != e and d["adversaire"] == j))]
        if D and "aerien" in x.cles_q:
            Z = [d for d in D if d["Q"].get("aerien") == "oui"]
            k = sum(("gagne" if d["equipe"] == e else "perdu") == d["resultat"] for d in Z)
            g("aerial_duels", len(Z), "annotee")
            g("aerial_duels_won", k, "annotee", len(Z))
            x.part("aerial_duel_success", e, k, sum(d["resultat"] != "non_visible" for d in Z), "annotee", j)
        av = lambda t: [a for a in (t["seq"]["actions"] if t["seq"] else []) if a["t"] < t["t"] and a["type"] in ("passe", "centre") and a["resultat"] == "reussi"]
        if x.tirs[e]:
            g("pre_assists", sum(len(av(t)) > 1 and av(t)[-1]["destinataire"] == t["joueur"] and av(t)[-2]["joueur"] == j and av(t)[-2]["destinataire"] == av(t)[-1]["joueur"] and t["resultat"] == "but" for t in x.tirs[e]), "calculee", len(x.tirs[e]))
        # réceptions sous pression
        Z = []
        for p in rec:
            i = x.instant(p["t_fin"] or p["t"])
            if i is not None and np.isfinite(x.P[AUTRE[e]][i, :, 0]).sum() >= x.r["joueurs_mini"] and p["Bm"] is not None:
                Z.append((p, float(np.nanmin(np.hypot(*(x.P[AUTRE[e]][i] - p["Bm"]).T)))))
        if Z:
            R = [p for p, d in Z if d <= x.r["rayon_pression_m"]]
            g("pressured_receptions", len(R), "estimee", len(Z))
            g("deep_receptions", sum(M.distance_but(*p["B"]) <= 20 for p, _ in Z), "calculee", len(Z))
            sort = [next((a for a in mine if a["t"] >= (p["t_fin"] or p["t"]) - .05), None) for p in R]
            sort = [a for a in sort if a and a["resultat"] in ("reussi", "rate")]
            x.part("pressure_escape_rate", e, sum(a["resultat"] == "reussi" for a in sort), len(sort), "estimee", j)
        # avant et après le ballon
        if (e, j) in x.pos and (e, j) not in x.m["physique_exclus"]:
            k = x.J[e].index(j)
            def dep(t0, t1):
                a, b = x.instant(t0), x.instant(t1)
                if a is None or b is None or b <= a or not np.isfinite(x.P[e][a:b + 1, k, 0]).all():
                    return None
                return float(np.hypot(*(x.P[e][b, k] - x.P[e][a, k])))
            for cle, v, nt in (("movement_before_reception", [dep((p["t_fin"] or p["t"]) - 2, p["t_fin"] or p["t"]) for p in rec], "mètres dans les 2 s avant de recevoir"), ("movement_after_pass", [dep(p["t_fin"] or p["t"], (p["t_fin"] or p["t"]) + 3) for p in P], "mètres dans les 3 s après sa passe")):
                v = [q for q in v if q is not None]
                if len(v) >= 3:
                    g(cle, moy(v), "estimee", len(v), nt)
        if (e, j) in x.pos:
            _positions(x, e, j, g)
        D = [d for d in x.D if d["equipe"] == e and d["joueur"] == j]
        if len(D) >= 3:
            g("lateral_options", moy([sum(abs(o["avance"]) <= 2 and o["p"] >= x.r["option_probabilite"] for o in d["options"]) for d in D]), "modele", len(D))
            g("expected_turnover_risk", 100 * moy([1 - d["p"] for d in D]), "modele", len(D), "risque moyen de perdre la passe choisie")
            q = [(max(0, next(o["gain"] for o in d["options"] if o["joueur"] == d["choisi"])) * d["p"], (1 - d["p"]) * next(o["danger"] for o in d["options"] if o["joueur"] == d["choisi"])) for d in D]
            if sum(b for _, b in q) > 1e-6:
                g("risk_reward_ratio", sum(a for a, _ in q) / sum(b for _, b in q), "modele", len(D), "menace gagnée attendue sur danger attendu ; au-dessus de 1 : le risque rapporte")
            Z = [d for d in D if np.hypot(*(np.array(d["adv"]) - d["depart"]).T).min() <= x.r["rayon_pression_m"]]
            if len(Z) >= 3:
                g("decision_under_pressure", moy([d["regret"] for d in Z]), "modele", len(Z), "regret moyen quand un adversaire est à moins de 3 m")
            g("free_player_identification", 100 * moy([np.hypot(*(np.array(d["adv"]) - next(o["vers"] for o in d["options"] if o["joueur"] == d["choisi"])).T).min() >= 5 for d in D]), "estimee", len(D), "part des passes vers un partenaire à 5 m ou plus de tout adversaire")
            G = [(d["depart"], np.array(d["adv"])) for d in D]
            g("shot_option_quality", moy([M.xg(*a) for a, _ in G]), "modele", len(G), "xG d'un tir pris à l'endroit de chaque passe")
            g("expected_possession_retention", 100 * moy(M.predire("conservation", np.array([M.f_etat(*a, int(np.hypot(*(b - a).T).min() <= 3))for a, b in G]))), "modele", len(G), "ballon encore tenu 5 s plus tard ; modèle faible (AUC 0,63) : comparer des groupes, jamais une action")
        U = [d for d in x.D if d["equipe"] == e and d["joueur"] != j]
        if len(U) >= 5:
            g("unused_passing_options", sum(d["meilleur"] == j and d["choisi"] != j and d["regret"] > .001 for d in U), "modele", len(U), "fois où il était la meilleure solution du modèle sans recevoir")
        C = [q for p in x.pertes[e] for q in x.pressions if (q["equipe"], q["joueur"]) == (e, j) and p["prise"] <= q["debut"] <= p["prise"] + 5]
        if x.pertes[e] and x.pressions and (e, j) in x.pos:
            g("counterpressures", len(C), "estimee", len(x.pertes[e]))
            g("successful_counterpressures", sum(q["succes"] for q in C), "estimee", len(C))
        if (e, j) in minutes and minutes[e, j] >= x.r["minutes_par90"]:
            v = {o["cle"]: o for o in x.out if o["equipe"] == e and o["joueur"] == j}
            for src, cle in (("goals", "goals_per_90"), ("non_penalty_goals", "non_penalty_goals_per_90"), ("non_penalty_xg", "non_penalty_xg_per_90"), ("expected_goals_xg", "xg_per_90"), ("expected_assists_xa", "xa_per_90"), ("xt_added", "xt_added_per_90"), ("xt_received", "xt_received_per_90")):
                if src in v:
                    g(cle, v[src]["valeur"] * 90 / minutes[e, j], v[src]["nature"], v[src]["n"], f"{minutes[e, j]:.0f} min jouées : un seul match ne fait pas une moyenne")


def gardiens(x):
    """Gardiens déclarés dans match.json, clé « gardiens »."""
    for g in x.m.get("gardiens", []):
        e, j = g.split(":")
        T = [t for t in x.tirs[AUTRE[e]] if t["resultat"] in ("cadre", "but")]
        if not T:
            continue
        b = sum(t["resultat"] == "but" for t in T)
        x.part("save_percentage", e, len(T) - b, len(T), "annotee", j)
        C = [t for t in T if "cadre_y" in t["Q"] and "cadre_z" in t["Q"] and t["A"] is not None]
        if len(C) == len(T):
            v = float(sum(M.predire("xg_cadre", M.f_cadre(*t["A"], t["Q"]["cadre_y"], t["Q"]["cadre_z"], int(t["Q"].get("corps") == "tete")))[0] for t in C))
            x.note("post_shot_xg_against", e, v, "modele", len(C), j)
            x.note("post_shot_xg_minus_goals_conceded", e, v - b, "modele", len(C), j, "un seul match : surtout du hasard")
            x.note("shot_stopping_efficiency", e, (v - b) / len(C), "modele", len(C), j, "un seul match : surtout du hasard")


def _positions(x, e, j, g):
    k, z = x.J[e].index(j), defaultdict(list)
    o = AUTRE[e]
    for i in x.ech(.5):
        if not np.isfinite(x.P[e][i, k, 0]):
            continue
        p = x.oriente(e, i, x.P[e][i, k])
        Q, _, _ = x.cadre(o, i, e)
        b = ballon(x, e, i)
        if len(Q) < x.r["joueurs_mini"]:
            continue
        if x.poss[i] == e:
            if x.porteur[i] != (e, j):
                z["fix"].append((np.hypot(*(Q - p).T) <= 5).sum())
                g_ = M.lignes(Q[:, 0])
                if g_:
                    z["pin"].append(abs(p[0] - g_["hauteurs"][-1]) <= 3)
                if b is not None:
                    z["ang"].append(abs(math.degrees(math.atan2(abs(p[1] - b[1]), p[0] - b[0]))))
        elif x.poss[i] == o:
            z["axe"].append(M.COULOIRS[2] < p[1] < M.COULOIRS[3])
            z["demi"].append(M.couloir(p[1]) in (1, 3))
            z["z14"].append(16.5 < p[0] <= M.X / 3 and M.Y / 3 <= p[1] <= 2 * M.Y / 3)
            z["surf"].append(p[0] < 16.5 and M.SURFACE[1] < p[1] < M.SURFACE[2])
            if b is not None:
                z["haut"].append(p[0] > b[0])
                z["rec"].append(np.hypot(*(p - b)))
    for c, cle, pct, nt in (("fix", "opponent_fixation", 0, "adversaires à moins de 5 m de lui, sans ballon : proximité, pas preuve de fixation"), ("pin", "defensive_line_pinning", 1, "part du temps à moins de 3 m de la dernière ligne adverse"), ("ang", "support_angle", 0, "0° : devant le ballon ; 90° : à côté ; 180° : derrière"),
                            ("axe", "central_corridor_protection", 1, "part du temps dans l'axe, ballon à l'adversaire"), ("demi", "half_space_protection", 1, "part du temps dans un demi-espace, ballon à l'adversaire"), ("z14", "zone_14_protection", 1, "part du temps dans la zone 14 devant notre surface"),
                            ("surf", "box_protection", 1, "part du temps dans notre surface, ballon à l'adversaire"), ("haut", "rest_attack_contribution", 1, "part du temps devant le ballon, ballon à l'adversaire"), ("rec", "defensive_support", 0, "mètres entre lui et le ballon adverse")):
        if len(z[c]) >= 10:
            g(cle, (100 if pct else 1) * moy(z[c]), "estimee", len(z[c]), nt)
    d = np.hypot(*(x.P[e][:, k] - x.ref[e, j]).T)
    d = d[np.isfinite(d)]
    if len(d) * x.dt >= 20:
        g("zone_departure", 100 * moy(d > 10), "estimee", len(d), "part du temps à plus de 10 m de sa place habituelle")


def contextes(x):
    """Les mêmes actions, triées par situation : une réussite n'a de sens qu'avec sa situation."""
    x.contextes = []
    N = defaultdict(lambda: [0, 0, 0., 0.])
    for e in EQ:
        trans = [(p["prise"], p["prise"] + x.r["fenetre_contre_attaque_s"]) for p in x.pertes[AUTRE[e]]]
        for p in x.passes[e]:
            if p["A"] is None or p["resultat"] not in ("reussi", "rate"):
                continue
            C, a, i = [], p["A"], x.instant(p["t"])
            C.append("premier tiers" if a[0] < 35 else "deuxième tiers" if a[0] < 70 else "dernier tiers")
            C += ["demi-espaces"] * int(M.couloir(a[1]) in (1, 3)) + ["zone 14"] * int(M.dans_zone14(*a)) + ["surface"] * int(M.dans_surface(*a))
            tr = any(u <= p["t"] <= v for u, v in trans)
            C.append("transition" if tr else "construction basse" if a[0] < 35 else "attaque placée")
            if p["adv"] is not None:
                C.append("sous pression" if np.hypot(*(p["adv"] - a).T).min() <= x.r["rayon_pression_m"] else "sans pression")
                A, _, _ = x.cadre(e, i)
                d = (np.hypot(*(A - a).T) <= 12).sum() - (np.hypot(*(p["adv"] - a).T) <= 12).sum()
                C += ["supériorité numérique"] * int(d > 0) + ["infériorité numérique"] * int(d < 0)
            for c in C:
                for j in ("", p["joueur"]):
                    q = N[e, j, c]
                    q[0] += 1
                    q[1] += p["resultat"] == "reussi"
                    q[2] += p["xp"] or 0
                    q[3] += p["gain"] or 0
    for (e, j, c), (n, k, xp, g) in N.items():
        x.contextes.append(dict(equipe=e, joueur=j, contexte=c, passes=n, reussies=k, attendues=round(xp, 1), xt=round(g, 4)))


def tout(x):
    for f in (contextes, conduites, possession, pression, transitions, physique, temps, joueurs, gardiens):
        f(x)
