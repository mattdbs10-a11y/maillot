"""Match inventé pour les tests : 50 minutes d'actions, positions sur quatre courtes fenêtres. Aucune donnée réelle."""
import csv
import json

import numpy as np

BASE = np.array([[18, 34], [22, 12], [20, 26], [20, 42], [22, 56], [36, 22], [34, 46], [48, 34], [52, 10], [54, 58], [60, 34]], float)  # 1 : gardien


def ecrire(f, cols, L):
    with open(f, "w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(cols)
        w.writerows(L)


def creer(d, graine=1):
    g = np.random.default_rng(graine)
    d.mkdir(parents=True, exist_ok=True)
    m = {"titre": "Match fictif", "equipes": {"nous": {"nom": "Équipe A"}, "adverse": {"nom": "Équipe B"}}, "periodes": [{"debut": 0, "fin": 1500, "nous_attaque": "droite"}, {"debut": 1500, "fin": 3000, "nous_attaque": "gauche"}],
         "evenements_couverts": [[0, 3000]], "gardiens": ["nous:1", "adverse:1"], "minutes": {f"{e}:{j}": 50 for e in ("nous", "adverse") for j in range(1, 12)}, "roles": {}, "analytique": {"rayon_pression_m": 9.0}}
    F = [(0, 90), (1350, 1385), (1600, 1635), (2930, 2990)]
    # placement : le bloc suit le ballon, avec un mouvement propre à chaque joueur
    phi, w = g.uniform(0, 6.28, (2, 11, 2)), g.uniform(.1, .5, (2, 11, 2))
    poss, ev, q = [], [], []
    t, eq, n = 2., 0, 0
    def place(e, j, t):
        """Position dans le repère de l'équipe (elle attaque à droite)."""
        a = 14 * np.sin(t / 23 + 3.14 * e)
        p = BASE[j] + [a + 12, 4 * np.sin(t / 11)] + (0 if j == 0 else 1) * np.array([3.5 * np.sin(w[e, j, 0] * t + phi[e, j, 0]), 2.5 * np.sin(w[e, j, 1] * t + phi[e, j, 1])])
        if j == 0:
            p = np.array([6 + 2 * np.sin(t / 9), 34 + 2 * np.sin(t / 7)])
        if j in (8, 9, 10):  # courses rapides régulières
            u = (t % 16)
            p = p + [min(u, 4) * 7.4 - max(0, min(u - 4, 6)) * 4.93 - 4, 0]
        return np.clip(p, [1, 1], [104, 67])
    def reel(e, p, t):
        droite = (t < 1500) == (e == 0)
        return p if droite else np.array([105, 68]) - p
    E = ["nous", "adverse"]
    def acte(t, tf, e, j, ty, res, dest="", adv="", b=None, **k):
        nonlocal n
        n += 1
        a = reel(e, place(e, j, t), t)
        b = place(e, dest - 1, tf) if b is None and dest else b
        b = reel(e, np.asarray(b, float), tf) if b is not None else ["", ""]
        ev.append([f"E{n}", round(t, 2), round(tf, 2), E[e], j + 1, ty, res, dest, adv, *(np.round(a, 1)), *(np.round(b, 1) if b is not None and b[0] != "" else ["", ""]), "complete", ""])
        for c, v in k.items():
            q.append([f"E{n}", c, v])
        return f"E{n}"
    while t < 2960:
        deb, e, j = t, eq, int(g.integers(1, 10))
        court = g.random() < .35
        if n:
            acte(t, t, e, j, "recuperation", "")
        fini = False
        for k in range(int(g.integers(1, 3) if court else g.integers(3, 14))):
            t += g.uniform(1, 2.2)
            r = g.random()
            if t > 2965 or (deb < 1500 < t + 3):
                break
            if r < .08:
                acte(t, t + 1.5, e, j, "conduite", "reussi", b=np.clip(place(e, j, t) + [g.uniform(4, 22), g.uniform(-6, 6)], [1, 1], [103, 67]))
                t += 1.5
            elif r < .13:
                acte(t, t, e, j, "dribble", ["reussi", "rate"][int(g.random() < .4)])
            elif r < .17:
                acte(t, t, e, j, "duel", ["gagne", "perdu"][int(g.random() < .5)], adv=int(g.integers(2, 12)), aerien=["oui", "non"][int(g.random() < .5)])
            elif r < .22 and k > 1:
                acte(t, t + .8, e, j, "centre", "rate", b=[98, 36], retrait=["oui", "non"][int(g.random() < .5)])
            else:
                b = int(g.choice([v for v in ((4, 5, 6) if t < 90 else range(1, 11)) if v != j]))  # peu de joueurs au début : assez de choix par joueur
                ko = g.random() < .13
                acte(t, t + 1.1, e, j, "passe", "rate" if ko else "reussi", "" if ko else b + 1, b=place(e, b, t + 1.1), pression=["oui", "non"][int(g.random() < .7)], touches=int(g.integers(1, 4)), pied_faible=["oui", "non"][int(g.random() < .8)],
                     **({"orientation": ["ouverte", "fermee"][int(g.random() < .5)], "scans_avant": int(g.integers(0, 5)), "scans_apres": int(g.integers(0, 2))} if not ko else {}), **({"profondeur": "oui"} if g.random() < .05 else {}))
                t += 1.1
                if ko:
                    acte(t, t, e, j, "perte", "")
                    fini = True
                    break
                j = b
        if not fini and t < 2960 and g.random() < .45:
            r = ["but", "cadre", "non_cadre", "contre"][int(g.choice(4, p=[.12, .33, .35, .2]))]
            k = {"grosse_occasion": ["oui", "non"][int(g.random() < .7)], "corps": "pied_droit"}
            if r in ("but", "cadre"):
                k |= {"cadre_y": round(g.uniform(-3.4, 3.4), 1), "cadre_z": round(g.uniform(.1, 2.3), 1)}
            if g.random() < .12:
                k["cpa"] = "penalty"
            t += 1
            n0 = reel(e, np.array([g.uniform(84, 100), g.uniform(24, 44)]), t)
            acte(t, t, e, j, "tir", r, **k)
            ev[-1][9:11] = np.round(n0, 1)
            t += .6
        if g.random() < .12:
            acte(t, t + 1, e, 7, "centre", "rate", b=[97, 34], cpa="corner", premier_contact=E[int(g.random() < .5)], second_ballon=E[int(g.random() < .5)])
            t += 1
        poss.append([round(deb, 2), round(t + .05, 2), E[e]])
        o = 1 - e
        for ty, r_ in (("tacle", ["gagne", "perdu"][int(g.random() < .4)]), ("interception", ""), ("degagement", ""), ("faute", "")):
            if g.random() < .15:
                acte(max(deb + .5, t - .5), max(deb + .5, t - .5), o, int(g.integers(1, 10)), ty, r_)
        if g.random() < .1:
            acte(t, t, o, 0, "arret", "")
        t += g.uniform(.4, 1.5)
        if deb < 1500 < t:
            t = 1502.
        eq = o
    P = []
    for a, b in F:
        for t in np.arange(a, b, .1):
            for e in (0, 1):
                for j in range(11):
                    P.append([round(t, 2), E[e], j + 1, *np.round(reel(e, place(e, j, t), t), 2)])
    (d / "match.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    ecrire(d / "evenements.csv", "id,t,t_fin,equipe,joueur,type,resultat,destinataire,adversaire,x,y,x2,y2,visibilite,note".split(","), ev)
    ecrire(d / "possessions.csv", ["debut", "fin", "equipe"], poss)
    ecrire(d / "positions.csv", ["t", "equipe", "joueur", "x", "y"], P)
    ecrire(d / "qualificatifs.csv", ["id", "cle", "valeur"], q)
    ecrire(d / "moments.csv", ["t", "type", "equipe", "detail"], [[1000, "remplacement", "nous", "entrée"], [2000, "changement_tactique", "adverse", ""], [1100, "remplacement", "adverse", ""], [2100, "changement_tactique", "nous", ""], [0, "score_initial", "nous", "1-0"]])
    return d
