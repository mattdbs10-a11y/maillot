#!/usr/bin/env python3
"""PFPI : note individuelle sur 10, à partir des statistiques d'un match et du poste. Réglages : modeles/pfpi.json.

  noter     DOSSIER [nous:7]                 notes, DOSSIER/pfpi.json et une fiche PDF par joueur noté
  calibrer  --par "Nom" [--base B]           repères de notre équipe, dès 20 matchs-joueurs par poste (accord de l'entraîneur)
  pros      DONNEES DECOUPE.json             repères professionnels provisoires (StatsBomb Open Data), réservé à la maintenance

Poste : clé « postes » de match.json ({"nous:7": "AIL"}), sinon « poste » du joueur dans mon-equipe.json.
Texte du rédacteur, facultatif : DOSSIER/fiches/textes.json, clé "pfpi nous:7" (forces, axes, accroche).
Jugements facultatifs sur TII et DQI, avec preuves : DOSSIER/pfpi-jugements.json
  {"nous:7": {"TII": {"note": 6.5, "preuves": ["O3", "O7", "E12"], "par": "analyste-tactique"}}}

6 = la performance médiane au même poste dans la population de repère. Une dimension sans donnée n'est pas notée et son poids est réparti.
"""
import argparse
import csv
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import boucle as B
import moteur as M

RACINE = Path(__file__).resolve().parent.parent
REGLAGE, PROS, INTERNE = RACINE / "modeles/pfpi.json", RACINE / "modeles/appris/pfpi_reperes.json", RACINE / "prive/referentiel/pfpi-reperes.json"
Erreur, exiger = B.Erreur, B.exiger
DIMS = ["TPI", "OII", "DII", "CCI", "API", "TII", "DQI"]
# indicateur : nom lisible, unité, sens, exposition a priori (lissage vers le repère quand il y a peu d'occasions)
IND = {"passe_vs_attendu": ("Réussite de passe par rapport à la difficulté", "points", 1, 15), "pertes": ("Pertes de balle", "pour 100 ballons joués", -1, 15), "passe_longue": ("Passes longues réussies", "%", 1, 5), "dribbles": ("Dribbles réussis", "%", 1, 3),
       "xt": ("Danger créé par la passe (xT)", "pour 90 min", 1, 20), "progressives": ("Passes progressives", "pour 90 min", 1, 20), "passes_avant_tir": ("Passes avant un tir", "pour 90 min", 1, 20), "xg": ("Qualité des occasions obtenues (xG)", "pour 90 min", 1, 20),
       "surface": ("Ballons joués dans la surface", "pour 90 min", 1, 20), "decisif": ("Buts et passes décisives", "pour 90 min", 1, 20),
       "ballons_gagnes": ("Ballons gagnés", "pour 100 passes adverses", 1, 80), "degagements": ("Dégagements", "pour 100 passes adverses", 1, 80), "fautes": ("Fautes", "pour 90 min", -1, 20), "arrets": ("Tirs cadrés arrêtés", "%", 1, 3), "buts_evites": ("Buts évités par rapport à la difficulté des tirs", "pour 10 tirs cadrés", 1, 3),
       "disponibilite": ("Part des passes de l'équipe reçues", "%", 1, 60), "xt_recu": ("Ballons reçus dans des zones utiles (xT)", "pour 90 min", 1, 20), "xg_chaine": ("Participation aux actions qui mènent à un tir (xG)", "pour 90 min", 1, 20),
       "distance_min": ("Distance", "m par min", 1, 0), "haute_vitesse_min": ("Distance à haute vitesse", "m par min", 1, 0), "sprints": ("Sprints", "pour 90 min", 1, 20),
       "solution_offerte": ("Temps où il est une solution de passe", "%", 1, 0), "equilibre": ("Part prise à l'équilibre préventif", "%", 1, 0), "entre_lignes": ("Disponibilité entre les lignes", "%", 1, 0), "ecart_meilleure_option": ("Écart avec la meilleure solution selon le modèle", "buts", -1, 0)}
N01 = NormalDist()


def reglage():
    R = json.loads(REGLAGE.read_text(encoding="utf-8"))
    for p, q in R["postes"].items():
        exiger(len(q["poids"]) == 7 and sum(q["poids"]) == 100, f"pfpi.json : les poids de {p} ne totalisent pas 100")
    return R


def indicateurs_de(R, poste, dim):
    return R["exceptions"].get(poste, {}).get(dim) or R["dimensions"][dim]["indicateurs"]


# ------------------------------------------------------------ valeurs brutes d'un joueur : {indicateur: (valeur, exposition)}

def bruts(g, eq, adv, duree):
    """g, eq, adv : fonctions clé -> (valeur, n) pour le joueur, son équipe, l'adversaire. duree : minutes codées du match."""
    v = lambda f, k: f(k)[0]
    def part(k):
        x, n = g(k)
        if isinstance(x, str):
            m = re.fullmatch(r"(\d+) sur (\d+)", x)
            return (100 * int(m[1]) / int(m[2]), int(m[2])) if m and int(m[2]) else None
        return (x, n) if x is not None and n else None
    mn = v(g, "minutes_played")
    if not mn or v(g, "total_passes") is None:
        return {}
    o = {}
    def p90(nom, x):
        if x is not None:
            o[nom] = (90 * x / mn, mn)
    x, n = g("pass_completion_above_expected")
    if x is not None and n:
        o["passe_vs_attendu"] = (x, n)
    bal = sum(v(g, k) or 0 for k in ("total_passes", "total_shots", "dribble_attempts"))
    if v(g, "turnovers") is not None and bal:
        o["pertes"] = (100 * min(1, v(g, "turnovers") / max(bal, v(g, "turnovers"))), bal)
    for nom, k in (("passe_longue", "long_pass_accuracy"), ("dribbles", "dribble_success"), ("arrets", "save_percentage")):
        if part(k):
            o[nom] = part(k)
    # zéro véritable, et non donnée absente : les tirs sont codés mais ce joueur, ou son équipe, n'a pas tiré
    tirs, eqt = v(g, "total_shots"), v(eq, "total_shots")
    p90("xt", v(g, "xt_added") if v(g, "xt_added") is not None else 0 if v(g, "total_passes") == 0 else None)
    p90("progressives", v(g, "progressive_passes") if v(g, "progressive_passes") is not None else 0 if v(g, "total_passes") == 0 else None)
    p90("passes_avant_tir", 0 if eqt == 0 else v(g, "key_passes"))
    p90("xg", 0 if tirs == 0 else v(g, "non_penalty_xg"))
    p90("xg_chaine", 0 if eqt == 0 else v(g, "xg_chain"))
    p90("surface", v(g, "box_touches"))
    if v(g, "goals") is not None:
        p90("decisif", v(g, "goals") + (v(g, "assists") or 0))
    pa, pe = v(adv, "total_passes"), v(eq, "successful_passes")
    t = min(1, mn / duree) if duree else None
    if pa and t:
        gagnes = [v(g, k) for k in ("ball_recoveries", "interceptions", "successful_tackles")]
        if gagnes[0] is not None:
            o["ballons_gagnes"] = (100 * sum(q or 0 for q in gagnes) / (pa * t), pa * t)
        if v(g, "clearances") is not None:
            o["degagements"] = (100 * v(g, "clearances") / (pa * t), pa * t)
    p90("fautes", v(g, "fouls_committed"))
    x, n = g("post_shot_xg_minus_goals_conceded")
    if x is not None and n:
        o["buts_evites"] = (10 * x / n, n)
    if pe and t and v(g, "offers_received") is not None:
        o["disponibilite"] = (100 * v(g, "offers_received") / (pe * t), pe * t)
    p90("xt_recu", v(g, "xt_received"))
    suivi = v(g, "total_distance") / v(g, "distance_per_minute") if v(g, "total_distance") and v(g, "distance_per_minute") else 0
    if suivi >= 20:  # vingt minutes suivies au moins, sinon l'extrait ne représente pas le match
        o["distance_min"] = (v(g, "distance_per_minute"), suivi)
        if v(g, "high_speed_running_distance") is not None:
            o["haute_vitesse_min"] = (v(g, "high_speed_running_distance") / suivi, suivi)
        if v(g, "sprint_count") is not None:
            o["sprints"] = (90 * v(g, "sprint_count") / suivi, suivi)
        for nom, k in (("solution_offerte", "time_spent_available"), ("equilibre", "rest_defence_contribution"), ("entre_lignes", "between_lines_availability")):
            if v(g, k) is not None:
                o[nom] = (v(g, k), g(k)[1] or 0)
    x, n = g("decision_regret")
    if x is not None and n and n >= 20:
        o["ecart_meilleure_option"] = (x, n)
    return o


# ------------------------------------------------------------ repères : population de matchs-joueurs au même poste

def rang(q, x):
    """Rang centile de x dans une table de quantiles, égalités au milieu."""
    a, b = np.searchsorted(q, x, "left"), np.searchsorted(q, x, "right")
    return float(np.clip((a + b) / 2 / len(q), .5 / len(q), 1 - .5 / len(q)))


def echelle(R, r):
    return float(np.clip(R["attendu"] + R["echelle_ecart_type"] * N01.inv_cdf(r), 0, 10))


def sous_notes(R, rep, poste, brut, dim):
    """[(indicateur, valeur, note, médiane, poids)] pour une dimension, dans un jeu de repères."""
    L, T = [], rep["postes"].get(poste, {}).get("indicateurs", {})
    for k, w in indicateurs_de(R, poste, dim).items():
        if k in brut and k in T:
            (x, n), t, (_, _, sens, k0) = brut[k], T[k], IND[k]
            y = (x * n + t["moyenne"] * k0) / (n + k0) if n + k0 else x
            r = rang(np.array(t["q"]), round(y, 5))
            L.append((k, x, echelle(R, r if sens > 0 else 1 - r), t["q"][len(t["q"]) // 2], w))
    return L


def composer(R, rep, poste, brut, dim):
    """(note de la dimension, sous-notes). None si moins de la moitié du poids des indicateurs est disponible."""
    L = sous_notes(R, rep, poste, brut, dim)
    w, tot = sum(q[4] for q in L), sum(indicateurs_de(R, poste, dim).values())
    if not L or w < .5 * tot:
        return None, L
    m = sum(q[2] * q[4] for q in L) / w
    t = rep["postes"][poste].get("dimensions", {}).get(dim)
    return (echelle(R, rang(np.array(t), round(m, 4))) if t else m), L


def reperes(R, lignes, mini, **meta):
    """lignes : [(poste, bruts)]. Deux passages : tables par indicateur, puis table de chaque dimension (une moyenne varie moins que ses parties)."""
    rep = {"version": R["version"], **meta, "postes": {}}
    for p in R["postes"]:
        Z = [b for q, b in lignes if q == p]
        T = {}
        for k in IND:
            v = [(b[k][0], b[k][1]) for b in Z if k in b]
            if len(v) >= mini:
                x, n = np.array(v, float).T
                m = float((x * n).sum() / n.sum()) if n.sum() else float(x.mean())
                y = (x * n + m * IND[k][3]) / np.maximum(n + IND[k][3], 1e-9)
                T[k] = {"n": len(v), "moyenne": round(m, 5), "q": np.quantile(y, np.linspace(0, 1, 101), method="nearest").round(5).tolist()}
        if not T:
            continue
        rep["postes"][p] = {"n": len(Z), "indicateurs": T}
        D = {}
        for d in DIMS:
            c = [composer(R, rep, p, b, d)[0] for b in Z]
            c = [q for q in c if q is not None]
            if len(c) >= mini:
                D[d] = np.quantile(c, np.linspace(0, 1, 101), method="nearest").round(4).tolist()
        rep["postes"][p]["dimensions"] = D
    return rep


def charger_reperes():
    exiger(PROS.exists(), "modeles/appris/pfpi_reperes.json absent")
    L = [("professionnels", json.loads(PROS.read_text(encoding="utf-8")))]
    if INTERNE.exists():
        L.insert(0, ("notre équipe", json.loads(INTERNE.read_text(encoding="utf-8"))))
    return L


# ------------------------------------------------------------ note

def mention(R, n):
    return next(m for s, m in R["mentions"] if n >= s)


def noter(R, reps, poste, brut, minutes, ballons, jugements=None):
    exiger(poste in R["postes"], f"poste inconnu : {poste!r}. Postes : {', '.join(R['postes'])}")
    P, dims, det = R["postes"][poste], {}, {}
    for d in DIMS:
        n, src, L = None, "", []
        j = (jugements or {}).get(d)
        if j:
            n, src = float(j["note"]), "jugement"
        else:
            for nom, rep in reps:
                n, L = composer(R, rep, poste, brut, d)
                if n is not None:
                    src = nom
                    break
        dims[d] = {"nom": R["dimensions"][d]["nom"], "note": None if n is None else round(n, 1), "poids": P["poids"][DIMS.index(d)], "source": src}
        if n is not None:
            det[d] = L
    w = sum(q["poids"] for q in dims.values() if q["note"] is not None)
    raisons = []
    if not minutes or minutes < R["minutes_min"]:
        raisons.append(f"{minutes:.0f} min codées, {R['minutes_min']} demandées" if minutes else "temps de jeu non renseigné (« minutes » dans match.json)")
    if poste != "GB" and ballons < R["ballons_min"]:
        raisons.append(f"{ballons:.0f} ballons joués, {R['ballons_min']} demandés")
    manque = [R["dimensions"][d]["nom"].lower() for d in P["essentielles"] if dims[d]["note"] is None]
    if manque:
        raisons.append("dimension essentielle sans donnée suffisante : " + ", ".join(manque))
    if w < 100 * R["part_min"]:
        raisons.append(f"{w} % du poids du poste est mesuré, {100 * R['part_min']:.0f} % demandés")
    o = {"poste": poste, "dimensions": dims, "note": None, "mention": "", "forces": [], "axes": [], "raisons": raisons}
    if raisons:
        o["justification"] = "Pas de note : " + " ; ".join(raisons) + "."
        return o
    for q in dims.values():
        q["poids_applique"] = round(100 * q["poids"] / w, 1) if q["note"] is not None else 0
    n = round(sum(q["note"] * q["poids"] for q in dims.values() if q["note"] is not None) / w, 1)
    f = lambda x: "0" if not x else f"{x:.{0 if abs(x) >= 20 else 1 if abs(x) >= 1 else 2}f}".replace(".", ",")
    S = [(s, k, x, m) for d, L in det.items() if dims[d]["poids"] for k, x, s, m, _ in L if (x or m) and brut[k][1] >= IND[k][3]]  # un dribble raté sur un seul essai n'est ni une force ni un axe
    S.sort(key=lambda q: -q[0])
    dire = lambda q: {"indicateur": q[1], "nom": IND[q[1]][0], "note": round(q[0], 1), "texte": f"{IND[q[1]][0]} : {f(q[2])} {IND[q[1]][1]} (repère {f(q[3])})"}
    k = min(3, len(S) // 2)
    o.update(note=n, mention=mention(R, n), forces=[dire(q) for q in S[:k]], axes=[dire(q) for q in S[::-1][:k]])
    V = sorted(((q["note"], q["nom"].lower()) for q in dims.values() if q["note"] is not None and q["poids"]), reverse=True)
    v = lambda q: f"{q:.1f}".replace(".", ",")
    vides = [q["nom"].lower() for q in dims.values() if q["note"] is None and q["poids"]]
    src = {q["source"] for q in dims.values() if q["note"] is not None}
    o["justification"] = f"{v(n)}/10, mention « {o['mention'].lower()} » pour le poste de {P['nom'].lower()}. Dimension la plus haute : {V[0][1]} ({v(V[0][0])}) ; la plus basse : {V[-1][1]} ({v(V[-1][0])})." \
        + (f" Sans donnée, donc non notées et sans effet sur la note : {', '.join(vides)}." if vides else "") \
        + (" Repère provisoire : joueurs professionnels au même poste, pas notre niveau." if "professionnels" in src else "") + (" Repère : nos propres matchs." if "notre équipe" in src else "") + (" Une partie repose sur un jugement argumenté." if "jugement" in src else "")
    return o


def empreinte(d):
    """Lie les notes aux données et aux postes qui les ont produites."""
    m = json.loads((Path(d) / "match.json").read_text(encoding="utf-8"))
    return hashlib.sha256((Path(d) / "analytique.json").read_bytes() + json.dumps([m.get(k) for k in ("minutes", "postes", "evenements_couverts") + (("duree_officielle_min",) if m.get("duree_officielle_min") else ())], sort_keys=True).encode()).hexdigest()[:16]


def lire(d):
    d = Path(d)
    f = d / "analytique.json"
    exiger(f.exists(), f"{f} absent : lancer analytique.py calculer")
    S, m = json.loads(f.read_text(encoding="utf-8")), json.loads((d / "match.json").read_text(encoding="utf-8"))
    T = {}
    for o in S["mesures"]:
        T.setdefault((o["equipe"], o["joueur"]), {})[o["cle"]] = (o["valeur"], o["n"])
    return S, m, T


def acces(T, e, j=""):
    q = T.get((e, j), {})
    return lambda k: q.get(k, (None, None))


def poste_de(m, e, j):
    p = {str(k): v for k, v in m.get("postes", {}).items()}.get(f"{e}:{j}")
    if not p and e == "nous" and m.get("mon_equipe") and B.EQUIPE.exists():
        i = {str(k).split(":")[-1]: v for k, v in m.get("effectif", {}).items()}.get(j)
        p = B.effectif()["joueurs"].get(i, {}).get("poste")
    if not p:
        return None
    R = reglage()["postes"]
    return p if p in R else next((k for k, q in R.items() if q["nom"].lower() == str(p).strip().lower()), None)


def lire_jugements(d, R):
    f = Path(d) / "pfpi-jugements.json"
    if not f.exists():
        return {}
    J, ids = json.loads(f.read_text(encoding="utf-8")), set()
    for g in (Path(d) / "evenements.csv", Path(d) / "observations.csv", Path(d).parent / "observations.csv"):
        if g.exists():
            with open(g, encoding="utf-8", newline="") as h:
                ids |= {r["id"] for r in csv.DictReader(h)}
    for q, D in J.items():
        for k, v in D.items():
            exiger(R["dimensions"].get(k, {}).get("jugement"), f"jugement sur {k} refusé : seules TII et DQI peuvent être jugées, les autres viennent des statistiques")
            exiger(isinstance(v.get("note"), (int, float)) and 0 <= v["note"] <= 10 and v.get("par", "").strip(), f"{q} {k} : note de 0 à 10 et auteur obligatoires")
            pr = set(v.get("preuves", []))
            exiger(len(pr) >= R["preuves_min"], f"{q} {k} : {R['preuves_min']} séquences au moins")
            exiger(pr <= ids, f"{q} {k} : preuve introuvable : {', '.join(sorted(pr - ids))}")
    return J


def noter_match(d, qui=None):
    R, reps = reglage(), charger_reperes()
    S, m, T = lire(d)
    J = lire_jugements(d, R)
    # vidéo sans temps morts : « minutes » et la durée sont alors en minutes officielles, comme les repères
    duree = m.get("duree_officielle_min") or sum(b - a for a, b in m.get("evenements_couverts") or []) / 60
    trop = [k for k, t in m.get("minutes", {}).items() if duree and float(t) > duree + 1]
    exiger(not trop, f"minutes : {', '.join(trop)} dépasse(nt) les {duree:.0f} min codées")
    out = {}
    for e, j in sorted(T, key=lambda q: (q[0] != "nous", len(q[1]), q[1])):
        c = f"{e}:{j}"
        if not j or (qui and c != qui) or (not qui and e != "nous"):
            continue
        p = poste_de(m, e, j)
        if not p:
            out[c] = {"note": None, "poste": None, "justification": f"Pas de note : poste absent ou inconnu. Codes : {', '.join(R['postes'])}.", "raisons": ["poste absent ou inconnu"]}
            continue
        g = acces(T, e, j)
        out[c] = noter(R, reps, p, bruts(g, acces(T, e), acces(T, "adverse" if e == "nous" else "nous"), duree), g("minutes_played")[0], g("touches")[0] or 0, J.get(c))
    exiger(out, f"{qui or 'aucun joueur'} absent du match")
    dates = {n: f"{r.get('date', r['version'])} {hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()[:6]}" for n, r in reps}
    for o in out.values():
        if o["note"] is not None:
            o["repere"] = R["version"] + " | " + " | ".join(f"{q['source']} {dates.get(q['source'], '')}".strip() for q in o["dimensions"].values() if q["poids"] and q["source"] not in ("", "jugement"))
    return {"version": R["version"], "empreinte": empreinte(d), "reperes": dates, "joueurs": out}, m


def fiche(d, c, o, m):
    import fiche as F
    e, j = c.split(":")
    v = lambda q: "–" if q is None else f"{q:.1f}".replace(".", ",")
    n = o["note"]
    ids = set()
    if (Path(d) / "evenements.csv").exists():
        with open(Path(d) / "evenements.csv", encoding="utf-8", newline="") as h:
            ids = {r["id"] for r in csv.DictReader(h)}
    X = F.textes(Path(d) / "fiches/textes.json", f"pfpi {c}", ids)
    exiger(set(X) <= {"forces", "axes", "accroche"} and all(len(X.get(k, [])) <= 3 for k in ("forces", "axes")), f"textes « pfpi {c} » : forces et axes (trois au plus) et accroche seulement")
    import statistiques as st
    nom = st.noms(m).get(f"{e}:{j}", (("n° " if j.isdigit() else "") + j,))[0]
    corps = F.tete(j, f"PFPI, {nom}", m["equipes"][e]["nom"], m.get("titre", ""), reglage()["postes"].get(o["poste"], {}).get("nom", "")) + "<div class=corps>"
    if n is not None:
        corps += f"<div class=g2 style='grid-template-columns:62mm 1fr;align-items:center'><div style='text-align:center'><div style='font-size:92px;font-weight:800;line-height:1'>{v(n)}</div><div style='font-size:14px;color:#4d5766'>sur 10</div><div style='font-size:19px;font-weight:700;margin-top:4px'>{html.escape(o['mention'])}</div></div>" + F.fig("indice", "Les sept dimensions", "Trait vertical : 6, la performance attendue au poste.") + "</div>"
        L = lambda t, Q: f"<section class=txt><h2>{t}</h2><ul>" + "".join(f"<li>{html.escape(q)}</li>" for q in X.get("axes" if "axes" in t else "forces") or [z["texte"] for z in Q]) + "</ul></section>"
        corps += "<div class=g2>" + L("Trois points forts" if min([q["note"] for q in o["forces"]], default=0) >= 6 else "Ses trois meilleurs indicateurs", o["forces"]) + L("Trois axes de progression", o["axes"]) + "</div>"
    corps += f"<section class=txt><h2>{'Justification' if n is not None else 'Pas de note'}</h2><p>{html.escape((X['accroche'] + ' ' if X.get('accroche') else '') + o['justification'])}</p></section></div>"
    I = [[q["nom"], q["note"], q["poids"]] for q in o.get("dimensions", {}).values()]
    F.page(Path(d) / "fiches" / f"pfpi-{e}-{re.sub(r'[^A-Za-z0-9]', '_', j)}", f"PFPI {j}", m["equipes"][e].get("couleur") or {"nous": "#c8372d", "adverse": "#2a78d6"}[e], f"<div class=page>{corps}</div>", {"indice": I})


def calibrer(base, par):
    """Repères internes depuis la mémoire longue : nos matchs, au moins 45 minutes, poste connu."""
    R = reglage()
    c = B.ouvrir(base)
    try:
        L = []
        z = c.execute("SELECT regles,version FROM matchs ORDER BY date DESC, id DESC").fetchone()
        exiger(z, "aucun match en mémoire")
        for x in c.execute("SELECT p.* FROM postes p JOIN matchs m ON m.id=p.match WHERE m.regles=? AND m.version=?", tuple(z)).fetchall():
            T = {}
            for r in c.execute("SELECT * FROM mesures WHERE match=?", (x["match"],)):
                T.setdefault((r["equipe"], r["joueur"]), {})[r["cle"]] = (r["valeur"] if r["texte"] is None else r["texte"], r["n"])
            g = acces(T, "nous", x["joueur"])
            if (g("minutes_played")[0] or 0) >= R["minutes_min"]:
                L.append((x["poste"], bruts(g, acces(T, "nous"), acces(T, "adverse"), x["duree"])))
    finally:
        c.close()
    n = {p: sum(q == p for q, _ in L) for p in R["postes"]}
    rep = reperes(R, L, R["reference_interne_min"], date=B.jour()[:10], par=par, source="nos matchs")
    exiger(rep["postes"], f"pas assez de matchs : {R['reference_interne_min']} matchs-joueurs demandés par poste. Aujourd'hui : " + ", ".join(f"{p} {k}" for p, k in n.items()))
    INTERNE.parent.mkdir(parents=True, exist_ok=True)
    INTERNE.write_text(json.dumps(rep, ensure_ascii=False), encoding="utf-8")
    print("Repères de notre équipe écrits pour : " + ", ".join(rep["postes"]) + ". Les notes calculées avec un autre repère ne leur sont plus comparables.")


# ------------------------------------------------------------ repères professionnels

POSTES_SB = {1: "GB", 2: "LAT", 3: "DC", 4: "DC", 5: "DC", 6: "LAT", 7: "LAT", 8: "LAT", 9: "MDC", 10: "MDC", 11: "MDC", 12: "AIL", 13: "MC", 14: "MC", 15: "MC", 16: "AIL", 17: "AIL", 18: "MOC", 19: "MOC", 20: "MOC", 21: "AIL", 22: "BU", 23: "BU", 24: "BU", 25: "BU"}


def match_pro(f):
    from collections import Counter, defaultdict
    import entrainer as T
    ev = json.loads(Path(f).read_text(encoding="utf-8"))
    fin = {}
    for e in ev:
        h, m, s = e["timestamp"].split(":")
        e["_t"] = int(h) * 60 + int(m) + float(s) / 60
        fin[e["period"]] = max(fin.get(e["period"], 0), e["_t"])
    deb = {p: sum(fin[q] for q in fin if q < p) for p in fin}
    duree = sum(fin.values())
    ici, tps, eq = {}, defaultdict(Counter), {}
    def pose(j, p, t):
        if j in ici:
            q, u = ici.pop(j)
            tps[j][q] += t - u
        if p:
            ici[j] = (p, t)
    C, E, xs, chaine, tirs = defaultdict(Counter), defaultdict(Counter), defaultdict(float), defaultdict(set), defaultdict(float)
    Z = defaultdict(lambda: defaultdict(float))
    xp = defaultdict(list)
    for e in ev:
        n, t = e["type"]["name"], deb[e["period"]] + e["_t"]
        if n in ("Starting XI", "Tactical Shift"):
            for q in e["tactics"]["lineup"]:
                eq[q["player"]["id"]] = e["team"]["id"]
                pose(q["player"]["id"], POSTES_SB[q["position"]["id"]], t)
            continue
        if "player" not in e:
            continue
        j, k = e["player"]["id"], e["team"]["id"]
        eq[j] = k
        if n == "Substitution":
            p = ici.get(j, (None,))[0]
            pose(j, None, t)
            r = e["substitution"]["replacement"]["id"]
            eq[r] = k
            pose(r, p, t)
            continue
        if n == "Player Off" and e.get("player_off", {}).get("permanent"):
            pose(j, None, t)
        if "location" not in e:
            continue
        a = T.xy(e["location"])
        c = C[j]
        if e["possession_team"]["id"] == k and n in ("Pass", "Shot", "Dribble", "Carry"):
            chaine[e["possession"]].add(j)
        if (n in ("Pass", "Shot", "Dribble", "Clearance", "Interception", "Ball Recovery", "Dispossessed", "Miscontrol", "Foul Committed") or n == "Duel" and e["duel"].get("type", {}).get("name") == "Tackle") and M.dans_surface(*a):
            c["box_touches"] += 1
        if n == "Pass":
            q = e["pass"]
            if q.get("outcome", {}).get("name") in ("Unknown", "Injury Clearance"):
                continue
            b, ok = T.xy(q["end_location"]), "outcome" not in q
            c["total_passes"] += 1
            E[k]["total_passes"] += 1
            if np.hypot(b[0] - a[0], b[1] - a[1]) > 25:
                c["long"] += 1
                c["long_ok"] += ok
            xp[j].append((*M.f_passe(*a, *b, int(q["height"]["name"] == "High Pass"), int(bool(e.get("under_pressure")))), ok))
            if ok:
                E[k]["successful_passes"] += 1
                Z[j]["xt_added"] += float(M.xt(*b) - M.xt(*a))
                c["progressive_passes"] += M.progressif(a, b)
                if "recipient" in q:
                    r = q["recipient"]["id"]
                    C[r]["offers_received"] += 1
                    Z[r]["xt_received"] += float(M.xt(*b))
            else:
                c["turnovers"] += 1
            c["key_passes"] += bool(q.get("shot_assist") or q.get("goal_assist"))
            c["assists"] += bool(q.get("goal_assist"))
        elif n == "Shot":
            q = e["shot"]
            c["total_shots"] += 1
            E[k]["total_shots"] += 1
            c["goals"] += q["outcome"]["name"] == "Goal"
            if q["type"]["name"] != "Penalty":
                Z[j]["non_penalty_xg"] += q["statsbomb_xg"]
                tirs[e["possession"]] += q["statsbomb_xg"]
            if q["outcome"]["name"] in ("Goal", "Saved", "Saved to Post") and len(q["end_location"]) == 3 and q["type"]["name"] != "Penalty":
                x = float(M.predire("xg_cadre", M.f_cadre(*a, (q["end_location"][1] - 40) * .9144, q["end_location"][2] * .9144, int(q["body_part"]["name"] == "Head")))[0])
                xs[k, "n"] += 1
                xs[k, "b"] += q["outcome"]["name"] == "Goal"
                xs[k, "x"] += x
        elif n == "Dribble":
            c["drib"] += 1
            c["drib_ok"] += e["dribble"]["outcome"]["name"] == "Complete"
            c["turnovers"] += e["dribble"]["outcome"]["name"] != "Complete"
        elif n in ("Dispossessed", "Miscontrol"):
            c["turnovers"] += 1
        elif n == "Ball Recovery" and not e.get("ball_recovery", {}).get("recovery_failure"):
            c["ball_recoveries"] += 1
        elif n == "Interception" and e["interception"]["outcome"]["name"] in ("Won", "Success", "Success In Play", "Success Out"):
            c["interceptions"] += 1
        elif n == "Duel" and e["duel"].get("type", {}).get("name") == "Tackle" and e["duel"].get("outcome", {}).get("name") in ("Won", "Success", "Success In Play", "Success Out"):
            c["successful_tackles"] += 1
        elif n == "Clearance":
            c["clearances"] += 1
        elif n == "Foul Committed":
            c["fouls_committed"] += 1
    for p, J in chaine.items():
        for j in J:
            Z[j]["xg_chain"] += tirs.get(p, 0)
    for j in list(ici):
        pose(j, None, duree)
    out = []
    for j, Q in tps.items():
        mn, p = sum(Q.values()), Q.most_common(1)[0][0]
        if mn < 60:
            continue
        c = C[j]
        g = {k: (c[k], None) for k in ("total_passes", "total_shots", "turnovers", "progressive_passes", "key_passes", "box_touches", "goals", "assists", "ball_recoveries", "interceptions", "successful_tackles", "clearances", "fouls_committed", "offers_received")}
        g.update({k: (Z[j][k], None) for k in ("xt_added", "xt_received", "non_penalty_xg", "xg_chain")})
        g.update(minutes_played=(mn, None), dribble_attempts=(c["drib"], None))
        if c["long"]:
            g["long_pass_accuracy"] = (100 * c["long_ok"] / c["long"], c["long"])
        if c["drib"]:
            g["dribble_success"] = (100 * c["drib_ok"] / c["drib"], c["drib"])
        if xp[j]:
            X = np.array(xp[j], float)
            g["pass_completion_above_expected"] = (100 * float((X[:, -1] - M.predire("xpasse", X[:, :-1])).mean()), len(X))
        k = eq[j]
        a = next(q for q in set(eq.values()) if q != k)
        if p == "GB" and xs[a, "n"]:
            g["save_percentage"] = (100 * (1 - xs[a, "b"] / xs[a, "n"]), int(xs[a, "n"]))
            g["post_shot_xg_minus_goals_conceded"] = (xs[a, "x"] - xs[a, "b"], int(xs[a, "n"]))
        f = lambda q: lambda cle: q.get(cle, (None, None))
        out.append((p, bruts(f(g), f({q: (v, None) for q, v in E[k].items()}), f({q: (v, None) for q, v in E[a].items()}), duree), mn, c["total_passes"] + c["total_shots"] + c["drib"]))
    return out


def pros(donnees, decoupe):
    from concurrent.futures import ProcessPoolExecutor
    R, S = reglage(), json.loads(Path(decoupe).read_text())
    f = lambda k: [str(Path(donnees) / "events" / f"{i}.json") for i in S[k]]
    with ProcessPoolExecutor(4) as ex:
        A, V = ([q for l in ex.map(match_pro, f(k), chunksize=4) for q in l] for k in ("train", "test"))
    import entrainer as T
    rep = reperes(R, [q[:2] for q in A], 100, source=T.SOURCE, population="Liga, Premier League, Serie A, Ligue 1, 2015-2016, hommes, professionnels, 60 minutes au moins", matchs=len(S["train"]))
    E = {}
    for p in R["postes"]:
        N = [noter(R, [("professionnels", rep)], p, b, mn, n)["note"] for q, b, mn, n in V if q == p]
        N = np.array([q for q in N if q is not None])
        E[p] = {"n": len(N), "moyenne": round(float(N.mean()), 2), "ecart_type": round(float(N.std()), 2), "part_8_et_plus": round(float((N >= 8).mean()), 3), "part_7_et_plus": round(float((N >= 7).mean()), 3), "part_moins_de_5": round(float((N < 5).mean()), 3), "min": float(N.min()), "max": float(N.max())}
        print(p, rep["postes"][p]["n"], E[p])
    rep["evaluation"] = {"matchs_non_vus": len(S["test"]), "notes": E}
    PROS.write_text(json.dumps(rep, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{PROS} : {PROS.stat().st_size / 1e3:.0f} ko")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("noter")
    q.add_argument("dossier")
    q.add_argument("joueur", nargs="?")
    q.add_argument("--sans-pdf", action="store_true")
    q = s.add_parser("calibrer")
    q.add_argument("--par", required=True)
    q.add_argument("--base", default=B.BASE, type=Path)
    q = s.add_parser("pros")
    q.add_argument("donnees")
    q.add_argument("decoupe")
    a = p.parse_args(argv)
    try:
        if a.cmd == "pros":
            pros(a.donnees, a.decoupe)
        elif a.cmd == "calibrer":
            exiger(a.par.strip(), "nom obligatoire")
            calibrer(a.base, a.par)
        else:
            N, m = noter_match(a.dossier, a.joueur)
            f = Path(a.dossier) / "pfpi.json"
            if a.joueur and f.exists():
                V = json.loads(f.read_text(encoding="utf-8"))
                if all(V.get(k) == N[k] for k in ("version", "reperes", "empreinte")):
                    N["joueurs"] = {**V["joueurs"], **N["joueurs"]}
            f.write_text(json.dumps(N, ensure_ascii=False, indent=1), encoding="utf-8")
            for c, o in N["joueurs"].items():
                print(f"{c:<9} {o['poste'] or '?':<4} {'–' if o['note'] is None else o['note']}  {o['justification']}")
                if o["note"] is not None and not a.sans_pdf and (not a.joueur or c == a.joueur):
                    fiche(a.dossier, c, o, m)
    except (Erreur, ValueError, OSError) as e:
        print("ERREUR :", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
