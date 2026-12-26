#!/usr/bin/env python3
"""Apprend les modèles du moteur sur les données ouvertes StatsBomb et mesure leurs erreurs sur des matchs jamais vus.

  python3 outils/entrainer.py DOSSIER_DONNEES DECOUPE.json

DOSSIER_DONNEES : events/ID.json et three-sixty/ID.json, téléchargés depuis github.com/statsbomb/open-data.
DECOUPE.json : listes d'identifiants train, test, externe, externe_f, s360_train, s360_test.
Les données ne sont ni copiées ni redistribuées : seuls des coefficients agrégés sont écrits dans modeles/appris/.
Licence StatsBomb : usage non commercial, source à citer avec le logo dans toute publication.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import moteur as M

ARRET = {"Corner", "Throw-in", "Goal Kick", "Free Kick", "Kick Off"}
SX, SY = M.X / 120, M.Y / 80
NX, NY = 16, 12


def xy(l):
    return min(max(l[0] * SX, 0), M.X), min(max(l[1] * SY, 0), M.Y)


def case(x, y, nx=NX, ny=NY):
    return min(nx - 1, int(x / M.X * nx)) * ny + min(ny - 1, int(y / M.Y * ny))


def lire_match(a):
    f, f360 = a
    ev = json.loads(Path(f).read_text(encoding="utf-8"))
    vues = {v["event_uuid"]: v["freeze_frame"] for v in json.loads(Path(f360).read_text(encoding="utf-8"))} if f360 else {}
    R = {k: [] for k in ("tir", "tirpos", "cadre", "passe", "passepos", "bouge", "xtir", "garde", "perte", "etat")}
    pen = [0, 0]
    A = []
    for e in ev:
        if "location" not in e or e["period"] > 4:
            continue
        h, m, s = e["timestamp"].split(":")
        e["_t"], e["_p"] = int(h) * 3600 + int(m) * 60 + float(s), e["period"]
        e["_eq"], (e["_x"], e["_y"]) = e["team"]["id"], xy(e["location"])
        e["_pr"] = int(bool(e.get("under_pressure")))
        n = e["type"]["name"]
        e["_n"] = n
        if n == "Shot":
            q = e["shot"]
            but, tete = q["outcome"]["name"] == "Goal", int(q["body_part"]["name"] == "Head")
            if q["type"]["name"] == "Penalty":
                pen[0] += but
                pen[1] += 1
            else:
                v = M.f_tir(e["_x"], e["_y"], tete, int(q["type"]["name"] == "Free Kick"), e["_pr"])
                R["tir"].append([*v, but])
                if "freeze_frame" in q:
                    D = [xy(p["location"]) for p in q["freeze_frame"] if not p["teammate"] and p["position"]["name"] != "Goalkeeper"]
                    G = next((xy(p["location"]) for p in q["freeze_frame"] if not p["teammate"] and p["position"]["name"] == "Goalkeeper"), None)
                    R["tirpos"].append([*v, *M.contexte_tir(e["_x"], e["_y"], D, G), but])
                if q["outcome"]["name"] in ("Goal", "Saved") and len(q["end_location"]) == 3:
                    R["cadre"].append([*M.f_cadre(e["_x"], e["_y"], (q["end_location"][1] - 40) * .9144, q["end_location"][2] * .9144, tete), but])
                R["xtir"].append([case(e["_x"], e["_y"]), but])
            A.append(e)
        elif n in ("Pass", "Carry"):
            q = e[n.lower()]
            e["_x2"], e["_y2"] = xy(q["end_location"])
            e["_ok"] = "outcome" not in q
            if q.get("outcome", {}).get("name") in ("Unknown", "Injury Clearance"):
                continue
            if n == "Pass" and q.get("type", {}).get("name") not in ARRET:
                haute = int(q["height"]["name"] == "High Pass")
                R["passe"].append([*M.f_passe(e["_x"], e["_y"], e["_x2"], e["_y2"], haute, e["_pr"]), e["_ok"]])
                v = vues.get(e["id"])
                if v and not haute:
                    adv = [xy(p["location"]) for p in v if not p["teammate"] and not p["keeper"]]
                    if len(adv) >= 6:
                        R["passepos"].append([*M.f_passe_pos((e["_x"], e["_y"]), (e["_x2"], e["_y2"]), adv), e["_ok"]])
            R["bouge"].append([case(e["_x"], e["_y"]), case(e["_x2"], e["_y2"]), e["_ok"]])
            A.append(e)
        elif n in ("Dribble", "Ball Recovery", "Interception", "Dispossessed", "Miscontrol", "Clearance", "Goal Keeper"):
            A.append(e)
    # ---- ce qui se passe ensuite
    N = len(A)
    t = np.array([e["_t"] for e in A])
    for i, e in enumerate(A):
        n = e["_n"]
        if n in ("Pass", "Carry", "Dribble"):
            p = A[i - 1] if i and A[i - 1]["_p"] == e["_p"] else None
            meme = int(bool(p) and p["_eq"] == e["_eq"])
            px = (p["_x"] if meme else M.X - p["_x"]) if p else e["_x"]
            av = e["_x"] - px
            v = M.f_etat(e["_x"], e["_y"], e["_pr"], av, av / max(e["_t"] - p["_t"], .5) if p else 0, meme)
            suite = [A[j] for j in range(i, min(N, i + 10)) if A[j]["_p"] == e["_p"]]
            buts = [z["_eq"] for z in suite if z["_n"] == "Shot" and z["shot"]["outcome"]["name"] == "Goal"]
            R["etat"].append([*v, e["_eq"] in buts, bool(buts) and e["_eq"] not in buts])
            j = i
            while j + 1 < N and A[j + 1]["_p"] == e["_p"] and t[j + 1] <= e["_t"] + 5:
                j += 1
            if j + 1 < N and A[j + 1]["_p"] == e["_p"]:
                R["garde"].append([*v, A[j + 1]["possession_team"]["id"] == e["_eq"] and all(A[k]["possession_team"]["id"] == e["_eq"] for k in range(i, j + 1))])
        perdu = (n == "Pass" and not e["_ok"]) or n in ("Dispossessed", "Miscontrol") or (n == "Dribble" and e["dribble"]["outcome"]["name"] == "Incomplete")
        if perdu:
            x, y = (e["_x2"], e["_y2"]) if n == "Pass" else (e["_x"], e["_y"])
            g = 0.
            for z in A[i + 1:i + 40]:
                if z["_p"] != e["_p"] or z["_t"] > e["_t"] + 15:
                    break
                if z["_n"] == "Shot" and z["_eq"] != e["_eq"] and z["shot"]["type"]["name"] != "Penalty":
                    g = 1 - (1 - g) * (1 - z["shot"]["statsbomb_xg"])
            R["perte"].append([x, y, g])
    return {k: np.array(v, dtype=np.float32) for k, v in R.items()}, pen


def charger(ids, d, avec360=False):
    with ProcessPoolExecutor(4) as ex:
        L = list(ex.map(lire_match, [(str(d / "events" / f"{i}.json"), str(d / "three-sixty" / f"{i}.json") if avec360 else None) for i in ids], chunksize=4))
    out = {k: np.concatenate([l[0][k] for l in L if len(l[0][k])]) for k in L[0][0] if any(len(l[0][k]) for l in L)}
    out["penalty"] = np.sum([l[1] for l in L], 0)
    return out


def juger(y, p, base):
    y, p = np.asarray(y, float), np.clip(p, 1e-6, 1 - 1e-6)
    ll = lambda q: float(-(y * np.log(q) + (1 - y) * np.log(1 - q)).mean())
    o = np.argsort(p)
    return {"n": len(y), "taux_reel": round(float(y.mean()), 4), "prediction_moyenne": round(float(p.mean()), 4), "auc": round(M.auc(y, p), 3), "brier": round(float(((p - y) ** 2).mean()), 4),
            "brier_sans_modele": round(float(((base - y) ** 2).mean()), 4), "log_loss": round(ll(p), 4), "log_loss_sans_modele": round(ll(np.full(len(y), np.clip(base, 1e-6, 1 - 1e-6))), 4),
            "calibration": [[round(float(p[q].mean()), 4), round(float(y[q].mean()), 4)] for q in np.array_split(o, 10)]}


SOURCE = "StatsBomb Open Data (github.com/statsbomb/open-data), usage non commercial. Coefficients agrégés, aucune donnée brute."


def ecrire(nom, d):
    M.APPRIS.mkdir(parents=True, exist_ok=True)
    (M.APPRIS / f"{nom}.json").write_text(json.dumps({"modele": nom, "version": M.VERSION, "source": SOURCE, **d}, ensure_ascii=False, indent=1), encoding="utf-8")


def logistique(nom, V, cle, jeu, evals, cible=-1, garde=None, **plus):
    coupe = lambda D: D[cle] if garde is None else D[cle][garde(D[cle])]
    Z, n = coupe(jeu), len(V)
    c, w, mu, sd = M.ajuster_logistique(Z[:, :n], Z[:, cible])
    ecrire(nom, {"type": "régression logistique", "variables": V, "constante": c, "poids": w.round(6).tolist(), "moyenne": mu.round(6).tolist(), "ecart": sd.round(6).tolist(),
                 "appris_sur": {"n": len(Z), "taux": round(float(Z[:, cible].mean()), 4)}, "evaluation": {}, **plus})
    M.modele.cache_clear()
    E = {k: juger(coupe(D)[:, cible], M.predire(nom, coupe(D)[:, :n]), Z[:, cible].mean()) for k, D in evals.items() if cle in D}
    d = M.modele(nom)
    ecrire(nom, {**{k: v for k, v in d.items() if k not in ("modele", "version", "source")}, "evaluation": E})
    M.modele.cache_clear()
    for k, v in E.items():
        print(f"{nom:18} {k:24} n={v['n']:7} AUC {v['auc']:.3f}  Brier {v['brier']:.4f} (sans modèle {v['brier_sans_modele']:.4f})  réel {v['taux_reel']:.3f} prédit {v['prediction_moyenne']:.3f}")


def miroir(c, nx=NX, ny=NY):
    return c // ny * ny + (ny - 1 - c % ny)


def main(d, decoupe):
    d, S = Path(d), json.loads(Path(decoupe).read_text())
    tr = charger(S["train"], d)
    ev = {"championnats, matchs non vus": charger(S["test"], d), "Coupe du monde H 2022": charger(S["externe"], d), "Coupe du monde F 2023": charger(S["externe_f"], d)}
    meta = {"matchs_appris": len(S["train"]), "competitions": "Liga, Premier League, Serie A, Ligue 1, 2015-2016, hommes, professionnels"}
    pen = tr["penalty"] + sum(v["penalty"] for v in ev.values())
    logistique("xg", M.V_TIR, "tir", tr, ev, penalty=round(float(pen[0] / pen[1]), 3), penalty_n=int(pen[1]), **meta)
    logistique("xg_positions", M.V_TIR_POS, "tirpos", tr, ev, **meta)
    logistique("xg_cadre", M.V_CADRE, "cadre", tr, ev, note="PSxG : tirs cadrés seulement, exige le point d'arrivée dans le but", **meta)
    logistique("xpasse", M.V_PASSE, "passe", tr, ev, note="Arrivée d'une passe ratée = endroit où elle est coupée, pas la cible visée : biais connu", **meta)
    logistique("conservation", M.V_ETAT, "garde", tr, ev, note="Possession toujours tenue 5 s plus tard", **meta)
    logistique("vaep_marquer", M.V_ETAT, "etat", tr, ev, cible=-2, horizon="10 actions", **meta)
    logistique("vaep_encaisser", M.V_ETAT, "etat", tr, ev, cible=-1, horizon="10 actions", **meta)
    a, b = charger(S["s360_train"], d, True), charger(S["s360_test"], d, True)
    logistique("xpasse_positions", M.V_PASSE_POS, "passepos", a, {"Euro H 2021, matchs non vus": b}, note="Passes à terre ou à mi-hauteur, au moins 6 adversaires visibles",
               matchs_appris=len(S["s360_train"]), competitions="Coupe du monde 2022 et Euro 2024, hommes, positions StatsBomb 360")
    comp = juger(b["passepos"][:, -1], M.predire("xpasse_positions", b["passepos"][:, :-1]), b["passepos"][:, -1].mean())
    # ---- xT : chaque action est doublée par son miroir gauche-droite, le terrain est symétrique
    def comptes(D):
        n = NX * NY
        B, T = D["bouge"].astype(int), D["xtir"].astype(int)
        B = np.concatenate([B, np.column_stack([miroir(B[:, 0]), miroir(B[:, 1]), B[:, 2]])])
        T = np.concatenate([T, np.column_stack([miroir(T[:, 0]), T[:, 1]])])
        nb, nt, but = np.bincount(B[:, 0], minlength=n), np.bincount(T[:, 0], minlength=n), np.bincount(T[:, 0], T[:, 1], minlength=n)
        W = np.zeros((n, n))
        ok = B[:, 2] == 1
        np.add.at(W, (B[ok, 0], B[ok, 1]), 1)
        return nb, nt, but, W / np.maximum(nb, 1)[:, None]
    def carte(D):
        nb, nt, but, W = comptes(D)
        c = np.stack(np.meshgrid((np.arange(NX) + .5) * M.X / NX, (np.arange(NY) + .5) * M.Y / NY, indexing="ij"), -1).reshape(-1, 2)
        a_priori = M.predire("xg", M.f_tir(c[:, 0], c[:, 1]))  # peu de tirs dans une case : on s'appuie sur le modèle xG
        return M.resoudre_xt(nt / np.maximum(nt + nb, 1), (but + 20 * a_priori) / (nt + 20), nb / np.maximum(nt + nb, 1), W).reshape(NX, NY)
    G, H = carte(tr), carte(ev["Coupe du monde H 2022"])
    G2 = carte(ev["Coupe du monde F 2023"])
    ecrire("xt", {"type": "chaîne de Markov, grille 16 x 12", "grille": G.round(5).tolist(), "actions": int(len(tr["bouge"])), "tirs": int(len(tr["xtir"])),
                  "evaluation": {"correlation_avec_CM_H_2022": round(float(np.corrcoef(G.ravel(), H.ravel())[0, 1]), 3), "correlation_avec_CM_F_2023": round(float(np.corrcoef(G.ravel(), G2.ravel())[0, 1]), 3)}, **meta})
    # ---- danger après la perte
    def pertes(D, nx=12, ny=8):
        P = np.concatenate([D["perte"], D["perte"] * [1, -1, 1] + [0, M.Y, 0]])
        i, j = np.minimum(nx - 1, (P[:, 0] / M.X * nx).astype(int)), np.clip((P[:, 1] / M.Y * ny).astype(int), 0, ny - 1)
        s, n = np.zeros((nx, ny)), np.zeros((nx, ny))
        np.add.at(s, (i, j), P[:, 2])
        np.add.at(n, (i, j), 1)
        k = np.array([.25, .5, .25])
        for ax in (0, 1):
            s, n = (np.apply_along_axis(lambda v: np.convolve(np.pad(v, 1, mode="edge"), k, "valid"), ax, z) for z in (s, n))
        return s / n
    G = pertes(tr)
    ecrire("danger_perte", {"type": "moyenne par case lissée, grille 12 x 8", "definition": "buts attendus de l'adversaire dans les 15 s après la perte (xG StatsBomb des tirs, hors penalty)", "grille": G.round(5).tolist(), "pertes": int(len(tr["perte"])),
                            "evaluation": {"correlation_avec_matchs_non_vus": round(float(np.corrcoef(G.ravel(), pertes(ev["championnats, matchs non vus"]).ravel())[0, 1]), 3), "correlation_avec_CM_F_2023": round(float(np.corrcoef(G.ravel(), pertes(ev["Coupe du monde F 2023"]).ravel())[0, 1]), 3)}, **meta})
    for n in ("xt", "danger_perte"):
        g = np.array(json.loads((M.APPRIS / f"{n}.json").read_text())["grille"])
        print(n, "min", g.min(), "max", g.max(), json.loads((M.APPRIS / f"{n}.json").read_text())["evaluation"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
