#!/usr/bin/env python3
"""Profils par rôle fonctionnel. Bibliothèque : modeles/roles.json. Rôles personnalisés : prive/referentiel/roles.json (même format).

  liste [FAMILLE]
  profil DOSSIER nous:6 ROLE      indicateurs du rôle, valeurs, poids, ce qui manque ; un score seulement s'il a un sens
  probables DOSSIER               famille de poste probable d'après la place moyenne, avec un niveau de confiance
  similaires nous:J06             joueurs au profil proche dans la mémoire longue
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import metriques
import moteur as M

RACINE = Path(__file__).resolve().parent.parent
INVERSES = {"turnovers", "dangerous_turnovers", "decision_regret", "decision_under_pressure", "marking_distance", "defensive_support", "expected_turnover_risk", "failed_passes", "support_distance", "fouls_committed", "decision_consistency"}


class Erreur(Exception):
    pass


def bibliotheque():
    B = json.loads((RACINE / "modeles/roles.json").read_text(encoding="utf-8"))
    f = RACINE / "prive/referentiel/roles.json"
    if f.exists():
        P = json.loads(f.read_text(encoding="utf-8"))
        B["roles"].update(P.get("roles", {}))
        B["familles"].update(P.get("familles", {}))
        B["score"].update(P.get("score", {}))
    return B


def poids(B, role):
    r = B["roles"][role]
    P = {k: B["score"]["poids_famille"] for k in B["familles"][r["famille"]]["indicateurs"]}
    P.update(r["poids"])
    return {k: v for k, v in P.items() if v}


def profil(mesures, e, j, role, reference=None, B=None):
    """reference : liste de {cle: valeur} de joueurs comparables (même famille, temps de jeu suffisant)."""
    B = B or bibliotheque()
    if role not in B["roles"]:
        raise Erreur(f"rôle inconnu : {role}")
    v = {o["cle"]: o for o in mesures if o["equipe"] == e and o["joueur"] == j and o["valeur"] is not None}
    L = []
    for k, p in poids(B, role).items():
        o = v.get(k)
        x = {"cle": k, "poids": p, "valeur": o and o["valeur"], "nature": o["nature"] if o else "indisponible", "n": o and o["n"], "centile": None}
        R = [r[k] for r in reference or [] if isinstance(r.get(k), (int, float))]
        if o and isinstance(o["valeur"], (int, float)) and len(R) >= B["score"]["reference_min"]:
            c = 100 * (np.sum(np.array(R) < o["valeur"]) + .5 * np.sum(np.array(R) == o["valeur"])) / len(R)
            x["centile"] = float(100 - c if k in INVERSES else c)
        L.append(x)
    tot, ok = sum(x["poids"] for x in L), sum(x["poids"] for x in L if x["centile"] is not None)
    s, raison = None, ""
    if not B["score"]["actif"]:
        raison = "score désactivé dans la bibliothèque"
    elif len(reference or []) < B["score"]["reference_min"]:
        raison = f"pas de score : {len(reference or [])} joueur(s) comparable(s) en mémoire, {B['score']['reference_min']} demandés"
    elif ok < B["score"]["part_min"] * tot:
        raison = f"pas de score : {100 * ok / tot:.0f} % du poids du rôle est mesuré, {100 * B['score']['part_min']:.0f} % demandés"
    else:
        s = sum(x["poids"] * x["centile"] for x in L if x["centile"] is not None) / ok
    return {"role": role, "indicateurs": L, "score": s, "raison": raison, "part_mesuree": ok / tot if tot else 0}


def probables(x, B=None):
    """Famille de poste la plus proche de la place moyenne dans l'équipe. Une place, pas une fonction."""
    B = B or bibliotheque()
    F = {f: d["place"] for f, d in B["familles"].items() if d.get("place")}
    out = []
    for e in ("nous", "adverse"):
        A = {j: np.array([x.oriente(e, i, x.P[e][i, k]) for i in x.ech(.5) if np.isfinite(x.P[e][i, k, 0])]) for k, j in enumerate(x.J[e])}
        A = {j: a for j, a in A.items() if len(a) * x.pas_s >= x.m["regles"]["duree_min_s"]}
        if len(A) < 7:
            continue
        C = {j: a.mean(0) for j, a in A.items()}
        h = np.array([c[0] for c in C.values()])
        w = np.array([c[1] for c in C.values()])
        for j, c in C.items():
            u = np.array([(c[0] - h.min()) / max(np.ptp(h), 1), abs(c[1] - w.mean()) / max(np.ptp(w) / 2, 1)])
            d = sorted((float(np.hypot(*(u - np.array(p)))), f) for f, p in F.items())
            conf = 1 - d[0][0] / max(d[1][0], 1e-6)
            out.append({"equipe": e, "joueur": j, "famille": d[0][1], "suivante": d[1][1], "confiance": "élevée" if conf > .5 else "moyenne" if conf > .25 else "faible", "secondes": len(A[j]) * x.pas_s})
    return out


def memoire(base, mini=450):
    """Profils cumulés par joueur dans la mémoire longue : moyenne pondérée par les minutes jouées."""
    import boucle
    if not Path(base).exists():
        return {}
    c = boucle.ouvrir(base)
    P = {}
    try:
        t = {(r["match"], r["equipe"], r["joueur"]): r["valeur"] for r in c.execute("SELECT * FROM mesures WHERE cle='minutes_played'")}
        for r in c.execute("SELECT * FROM mesures WHERE joueur<>'' AND valeur IS NOT NULL"):
            w = t.get((r["match"], r["equipe"], r["joueur"]))
            if w and r["equipe"] == "nous":
                q = P.setdefault((r["equipe"], r["joueur"]), {}).setdefault(r["cle"], [0, 0])
                q[0] += w * r["valeur"]
                q[1] += w
    finally:
        c.close()
    return {k: {**{c: a / b for c, (a, b) in v.items()}, "_minutes": max(b for _, b in v.values())} for k, v in P.items() if max(b for _, b in v.values()) >= mini}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("liste").add_argument("famille", nargs="?")
    q = s.add_parser("profil")
    for a in ("dossier", "joueur", "role"):
        q.add_argument(a)
    s.add_parser("probables").add_argument("dossier")
    s.add_parser("similaires").add_argument("joueur")
    a = p.parse_args(argv)
    try:
        B, dico = bibliotheque(), metriques.lire()
        import boucle
        if a.cmd == "liste":
            for k, r in B["roles"].items():
                if not a.famille or r["famille"] == a.famille:
                    print(f"{k:<28} {r['nom']:<40} {r['famille']} · surtout : {', '.join(dico[c]['nom'] for c in r['poids'])}")
        elif a.cmd == "profil":
            S = json.loads((Path(a.dossier) / "analytique.json").read_text(encoding="utf-8"))
            e, j = a.joueur.split(":")
            ref = memoire(boucle.BASE)
            m = json.loads((Path(a.dossier) / "match.json").read_text(encoding="utf-8"))
            moi = {str(k).split(":")[-1]: v for k, v in m.get("effectif", {}).items()}.get(j, j)
            R = profil(S["mesures"], e, j, a.role, [v for k, v in ref.items() if k != (e, moi)], B)
            print(f"{B['roles'][a.role]['nom']}, {a.joueur}")
            for x in sorted(R["indicateurs"], key=lambda x: -x["poids"]):
                l = dico[x["cle"]]
                print(f"  poids {x['poids']}  {l['nom']:<42} {'non mesuré : ' + l['donnees'] if x['valeur'] is None else str(x['valeur']) + ' ' + l['unite']}" + ("" if x["centile"] is None else f"  centile {x['centile']:.0f}"))
            print(f"Score : {R['score']:.0f} / 100" if R["score"] is not None else R["raison"])
        elif a.cmd == "probables":
            import analytique
            for x in probables(analytique.Match(a.dossier), B):
                print(f"{x['equipe']}:{x['joueur']:<6} {x['famille']:<22} confiance {x['confiance']}, sinon {x['suivante']} ({x['secondes']:.0f} s suivies)")
            print("Lecture de la place moyenne. Le rôle réel se confirme avec l'entraîneur, dans match.json, clé « roles ».")
        else:
            P = memoire(boucle.BASE)
            k = tuple(a.joueur.split(":"))
            if k not in P:
                raise Erreur("moins de 450 minutes en mémoire pour ce joueur")
            N = list(P)
            C = sorted(set.intersection(*(set(v) for v in P.values())) - {"_minutes", "minutes_played"})
            if len(C) < 5:
                raise Erreur("moins de cinq mesures communes")
            for i, v in M.similarite([[P[n][c] for c in C] for n in N], N.index(k), [P[n]["_minutes"] for n in N])[:5]:
                print(f"{':'.join(N[i])}  similarité {v:.2f} sur {len(C)} mesures")
    except (Erreur, ValueError, OSError) as e:
        print("ERREUR :", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
