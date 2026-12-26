#!/usr/bin/env python3
"""Statistiques d'équipe et individuelles, à partir d'actions codées et de positions suivies.

  nouveau   DOSSIER                                   fichiers vides et match.json
  positions DOSSIER SUIVI[@decalage] [SUIVI...]       positions.csv depuis outils/habillage.py suivre
  calculer  DOSSIER                                   statistiques.json, equipes.csv, joueurs.csv
  rapport   DOSSIER                                   rapport.html, et rapport.pdf si Chromium est présent

Une donnée absente est « non mesurable », jamais zéro. Définitions : modeles/statistiques.md
"""
import argparse, base64, csv, html, io, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

try:
    import numpy as np
    from PIL import Image
except ImportError as e:
    sys.exit(f"ERREUR : module absent ({e.name}). Installer : pip install -r outils/requirements-habillage.txt")

EV = "id,t,t_fin,equipe,joueur,type,resultat,destinataire,adversaire,x,y,x2,y2,visibilite,note".split(",")
PO = "debut,fin,equipe".split(",")
PS = "t,equipe,joueur,x,y".split(",")
PH = "equipe,joueur,distance_m,sprints,source".split(",")
EQ = ("nous", "adverse")
RESULTATS = {"passe": {"reussi", "rate", "non_visible"}, "centre": {"reussi", "rate", "non_visible"},
             "tir": {"but", "cadre", "non_cadre", "contre", "non_visible"}, "duel": {"gagne", "perdu", "non_visible"},
             "recuperation": {""}, "perte": {""},
             # facultatifs, lus par outils/analytique.py : sans eux, les mesures qui en dépendent restent « indisponibles »
             "conduite": {"reussi", "rate", "non_visible"}, "dribble": {"reussi", "rate", "non_visible"}, "tacle": {"gagne", "perdu", "non_visible"},
             "interception": {""}, "degagement": {""}, "faute": {""}, "arret": {""}}
REGLES = {"passe_longue_m": 25, "sens_passe_m": 2, "sprint_kmh": 25, "sprint_s": 1, "bloc_min_joueurs": 8,
          "duree_min_s": 5, "pourcentage_min": 10}
NM = None


class Erreur(Exception):
    pass


def exiger(t, m):
    if not t:
        raise Erreur(m)


def lire(f, cols, vide=False):
    if not f.exists():
        exiger(vide, f"fichier absent : {f}")
        return []
    with open(f, newline="", encoding="utf-8-sig") as h:
        r = csv.DictReader(h)
        exiger(r.fieldnames == cols, f"{f.name} : colonnes attendues {','.join(cols)}")
        return [{k: (v or "").strip() for k, v in l.items()} for l in r]


def nb(v, ou):
    if v == "":
        return None
    try:
        x = float(v.replace(",", "."))
    except ValueError:
        raise Erreur(f"{ou} : nombre illisible {v!r}")
    exiger(math.isfinite(x), f"{ou} : nombre invalide {v!r}")
    return x


def charger(d):
    d = Path(d)
    exiger((d / "match.json").exists(), f"{d}/match.json absent : lancer nouveau")
    try:
        m = json.loads((d / "match.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise Erreur(f"match.json illisible : {e}")
    X, Y = m.get("terrain", [105, 68])
    m["terrain"] = [X, Y]
    inconnues = set(m.get("regles", {})) - set(REGLES)
    exiger(not inconnues, f"règle inconnue : {', '.join(inconnues)}")
    m["regles"] = {**REGLES, **m.get("regles", {})}
    exiger(set(m["equipes"]) == set(EQ), "match.json : équipes « nous » et « adverse » attendues")
    exiger(m.get("periodes"), "match.json : au moins une période {debut, fin, nous_attaque}")
    fin = -1
    for p in m["periodes"]:
        exiger(p.get("nous_attaque") in ("gauche", "droite"), "periodes : nous_attaque vaut gauche ou droite")
        exiger(p["debut"] < p["fin"] and p["debut"] >= fin, "periodes : elles se chevauchent ou sont inversées")
        fin = p["fin"]
    # ---- actions
    ev, ids = lire(d / "evenements.csv", EV), set()
    for n, e in enumerate(ev, 2):
        o = f"evenements.csv ligne {n}"
        exiger(e["id"] and e["id"] not in ids, f"{o} : identifiant absent ou en double")
        ids.add(e["id"])
        exiger(e["equipe"] in EQ, f"{o} : équipe inconnue")
        exiger(e["type"] in RESULTATS, f"{o} : type inconnu {e['type']!r}")
        exiger(e["resultat"] in RESULTATS[e["type"]], f"{o} : résultat {e['resultat']!r} impossible pour {e['type']}")
        exiger(e["visibilite"] in ("complete", "partielle", "insuffisante"), f"{o} : visibilité inconnue")
        for k in ("t", "t_fin", "x", "y", "x2", "y2"):
            e[k] = nb(e[k], o)
        exiger(e["t"] is not None and periode(m, e["t"]) is not None, f"{o} : temps absent ou hors des périodes")
        exiger(e["t_fin"] is None or e["t_fin"] >= e["t"], f"{o} : fin avant le début")
        for a, b in (("x", "y"), ("x2", "y2")):
            exiger((e[a] is None) == (e[b] is None), f"{o} : {a} et {b} vont ensemble")
            if e[a] is not None:
                exiger(-3 <= e[a] <= X + 3 and -3 <= e[b] <= Y + 3, f"{o} : {a},{b} hors du terrain")
    # ---- possession
    po, fin = lire(d / "possessions.csv", PO, True), -1
    for n, p in enumerate(po, 2):
        o = f"possessions.csv ligne {n}"
        exiger(p["equipe"] in EQ + ("aucune",), f"{o} : équipe inconnue")
        p["debut"], p["fin"] = nb(p["debut"], o), nb(p["fin"], o)
        exiger(p["debut"] is not None and p["fin"] is not None and p["fin"] > p["debut"], f"{o} : intervalle invalide")
        exiger(p["debut"] >= fin - 1e-6, f"{o} : chevauche la précédente")
        fin = p["fin"]
    # ---- positions
    pos = {}
    for n, l in enumerate(lire(d / "positions.csv", PS, True), 2):
        exiger(l["equipe"] in EQ and l["joueur"], f"positions.csv ligne {n} : équipe ou joueur absent")
        v = [nb(l[k], f"positions.csv ligne {n}") for k in ("t", "x", "y")]
        exiger(None not in v, f"positions.csv ligne {n} : valeur absente")
        pos.setdefault((l["equipe"], l["joueur"]), []).append(v)
    for k, v in pos.items():
        a = np.array(sorted(v))
        exiger((np.diff(a[:, 0]) > 0).all(), f"positions.csv : {k[1]} ({k[0]}) a deux positions au même instant")
        pos[k] = a
    m["physique_exclus"] = {tuple(x.split(":")) for x in m.get("physique_exclus", [])}
    ph = {(l["equipe"], l["joueur"]): l for l in lire(d / "physique.csv", PH, True)}
    for l in ph.values():
        exiger(l["source"], "physique.csv : source (appareil) obligatoire")
    return d, m, ev, po, pos, ph


def couleurs(m):
    """Couleur du maillot, facultative dans match.json ; rouge et bleu par défaut."""
    for e in EQ:
        c = m["equipes"][e].get("couleur", DEFAUT[e])
        exiger(re.fullmatch(r"#[0-9a-fA-F]{6}", c), f"match.json : couleur de {e} attendue sous la forme #1f3a7a")
        COUL[e] = c


def gardien(m, k):
    return ":".join(k) in m.get("gardiens", [])


def montre(m, eq, j):
    """« individuel » dans match.json : équipes dont on sort les joueurs. Alors, seuls les numéros lus sont détaillés."""
    if "individuel" not in m:
        return True
    exiger(isinstance(m["individuel"], list) and set(m["individuel"]) <= set(EQ), "match.json : individuel est une liste, par exemple [\"nous\"]")
    return eq in m["individuel"] and j.isdigit()


def periode(m, t):
    return next((p for p in m["periodes"] if p["debut"] - 1e-6 <= t <= p["fin"] + 1e-6), None)


def hauteur(m, eq, t, x):
    """Distance à son propre but, en mètres."""
    p = periode(m, t)
    gauche = (p["nous_attaque"] == "gauche") == (eq == "nous")
    return m["terrain"][0] - x if gauche else x


def oriente(m, eq, t, x, y):
    """Repère où l'équipe attaque vers la droite."""
    h = hauteur(m, eq, t, x)
    return h, (y if abs(h - x) < 1e-9 else m["terrain"][1] - y)


def ou_est(pos, k, t):
    a = pos.get(k)
    if a is None or t is None:
        return None
    i = int(np.argmin(np.abs(a[:, 0] - t)))
    return a[i, 1:] if abs(a[i, 0] - t) <= .3 else None


def localiser(e, pos):
    """Départ et arrivée : coordonnées codées, sinon position suivie du joueur concerné."""
    a = np.array([e["x"], e["y"]]) if e["x"] is not None else ou_est(pos, (e["equipe"], e["joueur"]), e["t"])
    if e["x2"] is not None:
        return a, np.array([e["x2"], e["y2"]])
    autre = "adverse" if e["equipe"] == "nous" else "nous"
    if e["destinataire"]:
        return a, ou_est(pos, (e["equipe"], e["destinataire"]), e["t_fin"])
    if e["adversaire"] and e["type"] in ("passe", "centre"):
        return a, ou_est(pos, (autre, e["adversaire"]), e["t_fin"])
    return a, None


def morceaux(a):
    """Suites continues : ni perte de suivi, ni saut plus rapide qu'un humain (raccord ou correction)."""
    dt = np.diff(a[:, 0])
    c = np.where((dt > .15) | (np.hypot(*np.diff(a[:, 1:], axis=0).T) > 11 * dt + .15))[0] + 1
    return [z for z in np.split(a, c) if len(z) > 4 and z[-1, 0] - z[0, 0] >= 1]


def course(a, r):
    """Distance, durée suivie, sprints, vitesse. Positions lissées : l'image tremble, pas le joueur."""
    dist = duree = 0.
    sprints, vmax = 0, 0.
    for z in morceaux(a):
        dt = float(np.median(np.diff(z[:, 0])))
        n = max(1, int(round(1.2 / dt)))
        g = np.exp(-.5 * (np.arange(-n, n + 1) * dt / .4) ** 2)
        g /= g.sum()
        n2 = min(n, len(z) - 1)
        s = np.stack([np.convolve(np.pad(np.pad(z[:, j], n2, mode="reflect", reflect_type="odd"), n - n2, mode="edge"), g, "valid") for j in (1, 2)], 1)
        v = np.hypot(*np.diff(s, axis=0).T) / np.diff(z[:, 0])
        dist += float((v * np.diff(z[:, 0]))[v > .25].sum())
        duree += float(z[-1, 0] - z[0, 0])
        u = max(1, int(round(1 / dt)))  # vitesse tenue une seconde : une pointe d'un instant est une erreur de suivi
        if len(v) >= u:
            vmax = max(vmax, float(np.convolve(v, np.ones(u) / u, "valid").max()))
        long_ = 0.
        for x, q in zip(v * 3.6, np.diff(z[:, 0])):
            avant = long_
            long_ = long_ + q if x >= r["sprint_kmh"] else 0.
            if avant < r["sprint_s"] - 1e-6 <= long_:
                sprints += 1
    return dist, duree, sprints, vmax * 3.6


def possede(po, t):
    return next((p["equipe"] for p in po if p["debut"] <= t < p["fin"]), None)


def ratio(n, d, r, sinon=None):
    """Pourcentage seulement au-dessus du seuil d'effectif."""
    return {"n": n, "sur": d, "pct": round(100 * n / d) if d >= r["pourcentage_min"] else NM}


def moyenne(v):
    return {"valeur": round(float(np.mean(v)), 1), "n": len(v)} if len(v) else {"valeur": NM, "n": 0}


def compter(ev, eq, joueur, pos, m):
    r = m["regles"]
    moi = lambda e: e["equipe"] == eq and (joueur is None or e["joueur"] == joueur)
    p = [e for e in ev if moi(e) and e["type"] == "passe"]
    conn = [e for e in p if e["resultat"] != "non_visible"]
    s = {"passes": len(p), "passes_reussies": ratio(sum(e["resultat"] == "reussi" for e in p), len(conn), r)}
    lg, sens = [], []
    for e in p:
        a, b = localiser(e, pos)
        if a is not None and b is not None:
            lg.append(float(np.hypot(*(b - a))))
            sens.append(hauteur(m, eq, e["t_fin"] or e["t"], b[0]) - hauteur(m, eq, e["t"], a[0]))
    s["passes_mesurees"] = len(lg)
    s["passes_longues"] = sum(x > r["passe_longue_m"] for x in lg)
    s["passes_courtes"] = sum(x <= r["passe_longue_m"] for x in lg)
    s["longueur_moyenne"] = moyenne(lg)
    s["passes_avant"] = sum(x > r["sens_passe_m"] for x in sens)
    s["passes_arriere"] = sum(x < -r["sens_passe_m"] for x in sens)
    s["passes_laterales"] = len(sens) - s["passes_avant"] - s["passes_arriere"]
    t = [e["resultat"] for e in ev if moi(e) and e["type"] == "tir"]
    s.update(tirs=len(t), buts=t.count("but"), tirs_cadres=t.count("cadre") + t.count("but"), tirs_non_cadres=t.count("non_cadre"), tirs_contres=t.count("contre"), tirs_inconnus=t.count("non_visible"))
    c = [e["resultat"] for e in ev if moi(e) and e["type"] == "centre"]
    s.update(centres=len(c), centres_reussis=c.count("reussi"))
    g = j = inc = 0
    for e in ev:
        if e["type"] != "duel":
            continue
        cote = 1 if moi(e) else -1 if e["equipe"] != eq and (joueur is None or e["adversaire"] == joueur) else 0
        if cote:
            j += 1
            inc += e["resultat"] == "non_visible"
            g += e["resultat"] == ("gagne" if cote == 1 else "perdu")
    s.update(duels=j, duels_gagnes=ratio(g, j - inc, r))
    rec = [e for e in ev if moi(e) and e["type"] == "recuperation"]
    h = [(hauteur(m, eq, e["t"], a[0])) for e in rec for a in [localiser(e, pos)[0]] if a is not None]
    s.update(recuperations=len(rec), hauteur_recuperation=moyenne(h), pertes=sum(moi(e) and e["type"] == "perte" for e in ev))
    return s


def tiers(m, eq, a):
    h = np.array([hauteur(m, eq, t, x) for t, x, _ in a]) / m["terrain"][0]
    return [int(round(100 * v)) for v in ((h < 1 / 3).mean(), ((h >= 1 / 3) & (h < 2 / 3)).mean(), (h >= 2 / 3).mean())]


def mesurer_joueur(m, k, a, po, ph):
    eq = k[0]
    pas = float(np.median(np.diff(a[:, 0]))) if len(a) > 1 else 0
    D, T, S, V = course(a, m["regles"])
    h = np.array([hauteur(m, eq, t, x) for t, x, _ in a])
    qui = np.array([possede(po, t) or "" for t in a[:, 0]])
    s = {"duree_suivie_s": round(len(a) * pas, 1), "tiers": tiers(m, eq, a), "hauteur_moyenne": round(float(h.mean()), 1),
         "distance_m": round(D), "distance_par_min": round(D / T * 60) if T >= m["regles"]["duree_min_s"] else NM,
         "sprints": S, "vitesse_max_kmh": round(V, 1), "source_physique": "suivi vidéo"}
    for nom, q in (("avec", qui == eq), ("sans", (qui != eq) & (qui != "") & (qui != "aucune"))):
        s[f"hauteur_{nom}_ballon"] = round(float(h[q].mean()), 1) if q.sum() * pas >= m["regles"]["duree_min_s"] else NM
    if k in m["physique_exclus"]:  # position utilisable, mouvement trop incertain
        s.update(distance_m=NM, sprints=NM, distance_par_min=NM, vitesse_max_kmh=NM, source_physique="suivi vidéo trop incertain")
    p = ph.get(k)
    if p:  # une mesure GPS remplace l'estimation par l'image, elle ne s'y ajoute pas
        s.update(distance_m=nb(p["distance_m"], "physique.csv"), sprints=nb(p["sprints"], "physique.csv"), distance_par_min=NM, vitesse_max_kmh=NM, source_physique=p["source"])
    return s


def blocs(m, eq, pos, po):
    """Hauteur du bloc à chaque instant : moyenne des joueurs de champ suivis, si assez nombreux."""
    r, t = m["regles"], {}
    for (e, _), a in pos.items():
        if e == eq:
            for u, x, _ in a:
                t.setdefault(round(u, 2), []).append(hauteur(m, eq, u, x))
    if not t:
        return {k: {"valeur": NM, "duree_s": 0, "dernier": NM} for k in ("avec", "sans")}
    ts = np.array(sorted(t))
    pas = float(np.median(np.diff(ts))) if len(ts) > 1 else 0
    out = {}
    autre = "adverse" if eq == "nous" else "nous"
    for nom, q in (("avec", eq), ("sans", autre)):
        v = [t[u] for u in ts if len(t[u]) >= r["bloc_min_joueurs"] and possede(po, u) == q]
        d = len(v) * pas
        ok = d >= r["duree_min_s"]
        out[nom] = {"valeur": round(float(np.mean([np.mean(x) for x in v])), 1) if ok else NM, "duree_s": round(d, 1),
                    "dernier": round(float(np.mean([min(x) for x in v])), 1) if ok else NM}
    return out


def calculer(d):
    d, m, ev, po, pos, ph = charger(d)
    r = m["regles"]
    couv = m.get("evenements_couverts") or []
    S = {"match": m, "equipes": {}, "joueurs": [], "couverture": {
        "actions_s": round(sum(b - a for a, b in couv), 1) or NM, "actions": len(ev),
        "positions_s": round(max((len(a) * float(np.median(np.diff(a[:, 0]))) for a in pos.values() if len(a) > 1), default=0), 1),
        "actions_douteuses": sum(e["visibilite"] == "insuffisante" for e in ev)}}
    temps = {q: sum(p["fin"] - p["debut"] for p in po if p["equipe"] == q) for q in EQ + ("aucune",)}
    tenu = temps["nous"] + temps["adverse"]
    for eq in EQ:
        s = compter(ev, eq, None, pos, m)
        s["possession"] = {"pct": round(100 * temps[eq] / tenu) if tenu >= 30 else NM, "s": round(temps[eq], 1), "sur_s": round(tenu, 1), "sans_controle_s": round(temps["aucune"], 1)}
        s["bloc"] = blocs(m, eq, pos, po)
        h = [hauteur(m, eq, e["t"], a[0]) for e in ev if e["equipe"] == eq and e["type"] in ("passe", "centre", "tir") for a in [localiser(e, pos)[0]] if a is not None]
        s["hauteur_possession"] = moyenne(h)
        A = [a for k, a in pos.items() if k[0] == eq]
        C = [a for k, a in pos.items() if k[0] == eq and not gardien(m, k)]
        if A:
            s["tiers"] = tiers(m, eq, np.concatenate(C)) if C else NM
            J = [mesurer_joueur(m, k, a, po, ph) for k, a in pos.items() if k[0] == eq]
            V = [j for j in J if j["distance_m"] is not None]
            s.update(distance_m=round(sum(j["distance_m"] for j in V)) if V else NM, sprints=sum(j["sprints"] or 0 for j in V) if V else NM, joueurs_suivis=len(J), joueurs_mesures=len(V),
                     duree_joueurs_s=round(sum(j["duree_suivie_s"] for j in J)), source_physique=" + ".join(sorted({j["source_physique"] for j in J})))
        else:
            s.update(tiers=NM, distance_m=NM, sprints=NM, joueurs_suivis=0, joueurs_mesures=0, duree_joueurs_s=0, source_physique=NM)
        S["equipes"][eq] = s
    roles_, complets = m.get("roles", {}), noms(m)
    cles = {k for k in pos} | {(e["equipe"], e["joueur"]) for e in ev if e["joueur"]} | {("adverse" if e["equipe"] == "nous" else "nous", e["adversaire"]) for e in ev if e["type"] == "duel" and e["adversaire"]} | set(ph)
    vide = {"duree_suivie_s": 0, "tiers": NM, "hauteur_moyenne": NM, "distance_m": NM, "distance_par_min": NM, "sprints": NM, "vitesse_max_kmh": NM,
            "source_physique": NM, "hauteur_avec_ballon": NM, "hauteur_sans_ballon": NM}
    for k in sorted(cles, key=lambda k: (EQ.index(k[0]), not k[1].isdigit(), int(k[1]) if k[1].isdigit() else 0, k[1])):
        s = {"equipe": k[0], "joueur": k[1], "identifie": k[1].isdigit(), "role": roles_.get(f"{k[0]}:{k[1]}", ""), "nom": complets.get(f"{k[0]}:{k[1]}", ("", ""))[0]}
        s.update(compter(ev, k[0], k[1], pos, m))
        s.update(mesurer_joueur(m, k, pos[k], po, ph) if k in pos else vide)
        S["joueurs"].append(s)
    # ---- contrôle : la somme des joueurs ne peut pas dépasser l'équipe
    for eq in EQ:
        for c in ("passes", "tirs", "centres", "recuperations"):
            exiger(sum(j[c] for j in S["joueurs"] if j["equipe"] == eq) <= S["equipes"][eq][c], f"incohérence interne : {c}")
    S["joueurs"] = [j for j in S["joueurs"] if montre(m, j["equipe"], j["joueur"])]
    return d, m, ev, po, pos, S


# ---------------------------------------------------------------- écriture

LIGNES = [("possession", "Possession"), ("bloc_avec", "Hauteur du bloc avec ballon"), ("bloc_sans", "Hauteur du bloc sans ballon"),
          ("hauteur_possession", "Hauteur moyenne de possession"), ("hauteur_recuperation", "Hauteur moyenne de récupération"),
          ("tiers", "Occupation du terrain : défensif / médian / offensif"), ("passes", "Passes"), ("passes_reussies", "Passes réussies"),
          ("passes_longues", "Passes longues"), ("passes_courtes", "Passes courtes"), ("passes_avant", "Passes vers l'avant"),
          ("passes_laterales", "Passes latérales"), ("passes_arriere", "Passes vers l'arrière"), ("tirs", "Tirs"), ("tirs_cadres", "Tirs cadrés"),
          ("tirs_non_cadres", "Tirs non cadrés"), ("tirs_contres", "Tirs contrés"), ("centres", "Centres"), ("duels", "Duels joués"), ("duels_gagnes", "Duels gagnés"),
          ("recuperations", "Récupérations"), ("distance_m", "Distance totale"), ("sprints", "Sprints")]
INDIV = [("duree_suivie_s", "Temps suivi"), ("hauteur_moyenne", "Distance moyenne à son but"), ("hauteur_avec_ballon", "… son équipe a le ballon"),
         ("hauteur_sans_ballon", "… l'adversaire a le ballon")] + LIGNES[4:] + [("vitesse_max_kmh", "Vitesse max. sur 1 s")]


def txt(s, c, m):
    """Une valeur prête à lire, avec son effectif."""
    r, nm = m["regles"], "non mesurable"
    if c == "possession":
        p = s[c]
        return f"{p['pct']} % ({d1(p['s'])} s sur {d1(p['sur_s'])} s)" if p["pct"] is not None else f"{nm} ({d1(p['sur_s'])} s de ballon tenu)"
    if c.startswith("bloc_"):
        b = s["bloc"][c[5:]]
        return f"{d1(b['valeur'])} m ({d1(b['duree_s'])} s)" if b["valeur"] is not None else f"{nm} ({d1(b['duree_s'])} s)"
    v = s.get(c)
    if c in ("hauteur_possession", "hauteur_recuperation"):
        return f"{d1(v['valeur'])} m ({v['n']} action{'s' if v['n'] > 1 else ''})" if v["n"] else ("aucune localisée" if s["recuperations" if c.endswith("tion") and "recup" in c else "passes"] else "aucune action")
    if v is None:
        return nm
    if c == "tiers":
        return " / ".join(f"{x} %" for x in v)
    if c in ("passes_reussies", "duels_gagnes"):
        return f"{v['n']} sur {v['sur']}" + (f" ({v['pct']} %)" if v["pct"] is not None else "") if v["sur"] else ("0" if not s["passes" if c[0] == "p" else "duels"] else nm)
    if c in ("passes_longues", "passes_courtes", "passes_avant", "passes_laterales", "passes_arriere"):
        return f"{v}" + (f" sur {s['passes_mesurees']} mesurées" if s["passes_mesurees"] < s["passes"] else "")
    if c == "sprints" and s.get("joueurs_mesures", 0) < s.get("joueurs_suivis", 0):
        return f"{v} ({s['joueurs_mesures']} joueurs mesurés sur {s['joueurs_suivis']})"
    if c == "distance_m":
        return f"{milliers(v)} m" + (f" ({s['joueurs_mesures']} joueurs mesurés sur {s['joueurs_suivis']})" if s.get("joueurs_mesures", 0) < s.get("joueurs_suivis", 0) else "") + (f" ({s['distance_par_min']} m/min)" if s.get("distance_par_min") else "")
    if c == "duree_suivie_s":
        return f"{d1(v)} s"
    if c == "vitesse_max_kmh":
        return f"{d1(v)} km/h"
    if c.startswith("hauteur"):
        return f"{d1(v)} m"
    return f"{v:g}" if isinstance(v, float) else str(v)


def d1(x):
    return f"{x:.1f}".replace(".", ",")


def milliers(x):
    return f"{x:,.0f}".replace(",", " ")


def noms(m):
    """Noms de match.json, clé noms ({"nous:7": "Prénom Nom"}) : nom complet et nom court, avec l'initiale si deux joueurs partagent le nom."""
    N = {k: str(v).strip() for k, v in m.get("noms", {}).items() if str(v or "").strip()}
    fin = [(k.split(":")[0], v.split()[-1]) for k, v in N.items()]
    return {k: (v, v.split()[-1] if fin.count((k.split(":")[0], v.split()[-1])) == 1 else f"{v[0]}. {v.split()[-1]}") for k, v in N.items()}


def nom_joueur(j):
    n = f"{j['nom']} ({j['joueur']})" if j.get("nom") else f"N° {j['joueur']}" if j["identifie"] else "Numéro non lu"
    return n + (f", {j['role']}" if j["role"] else "" if j["identifie"] else f" ({j['joueur']})")


def cmd_calculer(a):
    d, m, ev, po, pos, S = calculer(a.dossier)
    (d / "statistiques.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=lambda o: sorted(":".join(x) for x in o) if isinstance(o, set) else o.item()), encoding="utf-8")
    with open(d / "equipes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["mesure"] + [m["equipes"][e]["nom"] for e in EQ])
        for c, n in LIGNES:
            w.writerow([n] + [txt(S["equipes"][e], c, m) for e in EQ])
    with open(d / "joueurs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["equipe", "joueur", "role"] + [n for _, n in INDIV])
        for j in S["joueurs"]:
            w.writerow([m["equipes"][j["equipe"]]["nom"], j["joueur"], j["role"]] + [txt(j, c, m) for c, _ in INDIV])
    l = max(len(n) for _, n in LIGNES)
    print(f"{'':{l}} | " + " | ".join(m["equipes"][e]["nom"] for e in EQ))
    for c, n in LIGNES:
        print(f"{n:{l}} | " + " | ".join(txt(S["equipes"][e], c, m) for e in EQ))
    k = S["couverture"]
    print(f"\n{len(S['joueurs'])} joueurs, {k['actions']} actions, dont {k['actions_douteuses']} à visibilité insuffisante. Écrit : statistiques.json, equipes.csv, joueurs.csv")
    for j in S["joueurs"]:
        if j["source_physique"] == "suivi vidéo" and j["vitesse_max_kmh"] > 26:
            print(f"À VÉRIFIER : {j['joueur']} ({m['equipes'][j['equipe']]['nom']}) atteint {d1(j['vitesse_max_kmh'])} km/h. Vraie course, ou suivi passé d'un joueur à un autre ?")
    if not k["actions_s"]:
        print("ATTENTION : evenements_couverts absent de match.json. Les comptes sont des minimums, pas des totaux.")


def cmd_nouveau(a):
    d = Path(a.dossier)
    exiger(not (d / "match.json").exists(), f"{d}/match.json existe déjà")
    d.mkdir(parents=True, exist_ok=True)
    (d / "match.json").write_text(json.dumps({"titre": "", "equipes": {"nous": {"nom": "Nous"}, "adverse": {"nom": "Adversaire"}}, "terrain": [105, 68],
        "periodes": [{"debut": 0, "fin": 2700, "nous_attaque": "droite"}], "evenements_couverts": [], "roles": {}, "regles": REGLES}, ensure_ascii=False, indent=1), encoding="utf-8")
    for f, c in (("evenements.csv", EV), ("possessions.csv", PO), ("positions.csv", PS)):
        if not (d / f).exists():
            (d / f).write_text(",".join(c) + "\n", encoding="utf-8")
    print(f"{d} prêt : remplir match.json, evenements.csv, possessions.csv, puis positions.")


def cmd_positions(a):
    """Assemble plusieurs suivis. Un joueur sans numéro garde son nom d'un suivi à l'autre s'il est au même endroit au raccord."""
    d = Path(a.dossier)
    lots = []
    for s in a.suivis:
        c, _, o = s.partition("@")
        z, r = np.load(Path(c) / "suivi.npz"), json.loads((Path(c) / "reglage.json").read_text(encoding="utf-8"))
        num = {j["id"]: str(j.get("numero", "")) for j in r["joueurs"]}
        # hors de l'image, une position est supposée : elle ne compte pas
        lar, hau = Image.open(next((Path(c) / "images").glob("*.jpg"))).size
        q = np.einsum("fab,fkb->fka", z["W2I"], np.concatenate([z["T"], np.ones(z["T"].shape[:2] + (1,))], 2))
        px, py = q[..., 0] / q[..., 2], q[..., 1] / q[..., 2]
        F = np.where((px > 0) & (px < lar) & (py > 0) & (py < hau), z["F"], 0)
        eq = list(r["equipes"])
        exiger(set(eq) == set(EQ), f"{c} : dans reglage.json, les équipes doivent s'appeler nous et adverse")
        lots.append(dict(c=c, t=r["debut"] + np.arange(len(z["T"])) / 25 + float(o or 0), T=z["T"], F=F, ids=[str(i) for i in z["ids"]], camp=[eq[k] for k in z["camp"]], num=num))
    lots.sort(key=lambda l: l["t"][0])
    prec, libre, sortie, rap = None, {e: 1 for e in EQ}, [], []
    for l in lots:
        n = len(l["ids"])
        nom = [l["num"].get(i, "") for i in l["ids"]]
        if prec and l["t"][0] - prec["t"][-1] < .5:
            A, B = l["T"][0], prec["T"][-1]
            C = [(float(np.hypot(*(A[i] - B[j]))), i, j) for i in range(n) for j in range(len(prec["nom"])) if l["camp"][i] == prec["camp"][j]
                 and l["F"][0, i] >= .012 and prec["F"][-1, j] >= .012]
            pris = set()
            for e, i, j in sorted(C):
                if e > 2.5 or i in pris or ("p", j) in pris:
                    continue
                pris |= {i, ("p", j)}
                if not nom[i]:
                    nom[i] = prec["nom"][j]
                elif prec["nom"][j] != nom[i]:
                    if prec["nom"][j].startswith("?"):  # le numéro lu plus tard vaut pour ce qui précède
                        vieux = prec["nom"][j]
                        sortie = [[t, q, nom[i] if (q == l["camp"][i] and k == vieux) else k, x, y] for t, q, k, x, y in sortie]
                        rap.append(f"{vieux} ({l['camp'][i]}) devient {nom[i]}")
                    else:
                        rap.append(f"DÉSACCORD vers {l['t'][0]:.1f} s : {prec['nom'][j]} puis {nom[i]} au même endroit ({l['camp'][i]})")
            for e in EQ:  # un seul joueur sans suite de chaque côté : c'est le même, par élimination
                R = [(i, j) for i in range(n) for j in range(len(prec["nom"])) if l["camp"][i] == prec["camp"][j] == e and i not in pris and ("p", j) not in pris]
                if len(R) == 1 and not nom[R[0][0]]:
                    nom[R[0][0]] = prec["nom"][R[0][1]]
                    rap.append(f"{nom[R[0][0]]} ({e}) relié par élimination vers {l['t'][0]:.1f} s")
        for i in range(n):
            if not nom[i]:
                nom[i] = f"?{libre[l['camp'][i]]}"
                libre[l["camp"][i]] += 1
        exiger(len({(c, k) for c, k in zip(l["camp"], nom)}) == n, f"{l['c']} : deux joueurs portent le même nom après raccord")
        for f in range(0, len(l["t"]), a.pas):
            if prec is not None and l["t"][f] <= prec["t"][-1] + 1e-6:
                continue
            for i in range(n):
                if l["F"][f, i] >= .012:
                    sortie.append([round(float(l["t"][f]), 2), l["camp"][i], nom[i], round(float(l["T"][f, i, 0]), 2), round(float(l["T"][f, i, 1]), 2)])
        l["nom"], prec = nom, l
        rap.append(f"{l['c']} : {l['t'][0]:.1f} à {l['t'][-1]:.1f} s, {100 * (l['F'] >= .012).mean():.0f} % des positions fiables")
    with open(d / "positions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(PS)
        w.writerows(sortie)
    print("\n".join(rap) + f"\n{len(sortie)} positions écrites")


# ---------------------------------------------------------------- rapport

TIRETS = 'stroke-dasharray="1.6 1.1"'
DEFAUT = {"nous": "#c8372d", "adverse": "#2a78d6"}
COUL = dict(DEFAUT)


def terrain(contenu, m, w=100, fleche=True, fond="#f3f6f1"):
    X, Y = m["terrain"]
    l = 'fill="none" stroke="#a9b3a5" stroke-width=".35"'
    s = [f'<svg viewBox="-1 -1 {X + 2} {Y + (7 if fleche else 2)}" style="width:{w}%" font-family="Inter,Arial,sans-serif"><rect width="{X}" height="{Y}" fill="{fond}"/>']
    fin = [f'<rect width="{X}" height="{Y}" {l}/><path d="M{X / 2} 0V{Y}" {l}/><circle cx="{X / 2}" cy="{Y / 2}" r="9.15" {l}/>']
    for x in (0, X - 16.5):
        fin.append(f'<rect x="{x}" y="{Y / 2 - 20.16}" width="16.5" height="40.32" {l}/>')
    for x in (0, X - 5.5):
        fin.append(f'<rect x="{x}" y="{Y / 2 - 9.16}" width="5.5" height="18.32" {l}/>')
    if fleche:
        fin.append(f'<path d="M{X / 2 - 10} {Y + 3.6}h18m-2 -1.3l2 1.3l-2 1.3" fill="none" stroke="#5c665a" stroke-width=".5"/><text x="{X / 2 - 12}" y="{Y + 4.6}" text-anchor="end" font-size="3" fill="#5c665a">sens d\'attaque</text>')
    return s[0] + contenu.replace("@@", "".join(fin)) + ("" if "@@" in contenu else "".join(fin)) + "</svg>"


def thermique(m, eq, A):
    X, Y = m["terrain"]
    g = np.zeros((int(Y), int(X)))
    for a in A:
        for t, x, y in a:
            u, v = oriente(m, eq, t, x, y)
            g[min(int(Y) - 1, max(0, int(v))), min(int(X) - 1, max(0, int(u)))] += 1
    k = np.exp(-.5 * (np.arange(-9, 10) / 3.) ** 2)
    for ax in (0, 1):
        g = np.apply_along_axis(lambda z: np.convolve(z, k, "same"), ax, g)
    g = g / g.max() if g.max() else g
    c = np.array([int(COUL[eq][i:i + 2], 16) for i in (1, 3, 5)])
    fonce = c * .45
    q = g[..., None]
    rgb = np.where(q < .6, 255 + (c - 255) * (q / .6), c + (fonce - c) * ((q - .6) / .4))
    al = np.clip(g * 6, 0, 1) * .95
    im = Image.fromarray(np.dstack([rgb, al * 255]).astype(np.uint8), "RGBA").resize((int(X) * 5, int(Y) * 5), Image.BICUBIC)
    b = io.BytesIO()
    im.save(b, "PNG")
    return terrain(f'<image href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}" width="{X}" height="{Y}" preserveAspectRatio="none"/>@@', m)


def carte_passes(m, eq, ev, pos):
    s = []
    for e in ev:
        if e["equipe"] == eq and e["type"] in ("passe", "centre"):
            a, b = localiser(e, pos)
            if a is None or b is None:
                continue
            (x, y), (u, v) = oriente(m, eq, e["t"], *a), oriente(m, eq, e["t_fin"] or e["t"], *b)
            L = math.hypot(u - x, v - y)
            if L < .5:
                continue
            ok, dx, dy = e["resultat"] == "reussi", (u - x) / L, (v - y) / L
            st = f'stroke="{COUL[eq] if ok else "#3c443b"}" stroke-width=".55" fill="none"'
            s.append(f'<path d="M{x:.1f} {y:.1f}L{u:.1f} {v:.1f}" {st} {"" if ok else TIRETS}/>'
                     f'<path d="M{u - dx * 2 - dy:.1f} {v - dy * 2 + dx:.1f}L{u:.1f} {v:.1f}L{u - dx * 2 + dy:.1f} {v - dy * 2 - dx:.1f}" {st}/><circle cx="{x:.1f}" cy="{y:.1f}" r=".8" fill="{COUL[eq] if ok else "#3c443b"}"/>')
    return terrain("@@" + "".join(s), m)


def carte_hauteurs(m, eq, s):
    X, Y = m["terrain"]
    v = [("Bloc sans ballon", s["bloc"]["sans"]["valeur"]), ("Bloc avec ballon", s["bloc"]["avec"]["valeur"]),
         ("Récupération", s["hauteur_recuperation"]["valeur"]), ("Possession", s["hauteur_possession"]["valeur"])]
    o = "".join(f'<rect x="{X * i / 3:.2f}" width="{X / 3:.2f}" height="{Y}" fill="{COUL[eq]}" opacity="{.03 + .05 * i}"/>' for i in range(3)) + "@@"
    for i, (n, x) in enumerate([k for k in v if k[1] is not None]):
        y = 9 + i * 15
        g = x > X * .52
        o += f'<path d="M{x} 2V{Y - 2}" stroke="{COUL[eq]}" stroke-width=".7" {TIRETS if "avec" not in n and "Poss" not in n else ""}/><circle cx="{x}" cy="{y}" r="1.4" fill="{COUL[eq]}"/><text x="{x + (-3 if g else 3)}" y="{y + 1.4}" text-anchor="{"end" if g else "start"}" font-size="4" font-weight="600" fill="#1c211b" stroke="#f3f6f1" stroke-width="1" paint-order="stroke">{n} : {d1(x)} m</text>'
    return terrain(o, m)


def barre(parts):
    """Barre empilée : (libellé, valeur %, couleur, encre)."""
    return '<div class="barre">' + "".join(f'<div style="flex:{max(v, .01)};background:{c};color:{e}">{f"{v} %" if v >= 12 else ""}</div>' for _, v, c, e in parts if v > 0) + "</div>"


def tiers_html(eq, t):
    if t is None:
        return '<p class="nm">Occupation du terrain : non mesurable</p>'
    c = COUL[eq]
    ton = [f"color-mix(in srgb,{c} {p}%,white)" for p in (28, 60, 100)]
    return barre(list(zip(("", "", ""), t, ton, ("#1c211b", "#1c211b", "#fff")))) + '<div class="leg">' + "".join(f'<span><i style="background:{x}"></i>{n} {v} %</span>' for n, v, x in zip(("Tiers défensif", "Tiers médian", "Tiers offensif"), t, ton)) + "</div>"


def paragraphes(x):
    x = [x] if isinstance(x, str) else x or []
    return "".join(f"<p>{html.escape(p)}</p>" for p in x)


def liste(x):
    return "<ul>" + "".join(f"<li>{html.escape(p)}</li>" for p in x or []) + "</ul>" if x else ""


CSS = """@page{size:A4;margin:14mm 13mm 15mm}*{box-sizing:border-box}body{font:10.5pt/1.45 Inter,Arial,sans-serif;color:#1c211b;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
@media screen{body{max-width:900px;margin:24px auto;padding:0 20px}}h1{font-size:25pt;line-height:1.1;margin:0 0 4px;letter-spacing:-.02em}h2{font-size:15pt;margin:22px 0 8px;letter-spacing:-.01em;break-after:avoid}h3{font-size:11.5pt;margin:12px 0 5px;break-after:avoid}
p{margin:0 0 7px}ul{margin:0 0 8px;padding-left:17px}li{margin:0 0 4px}.sous{color:#5c665a}.page{break-before:page}.deux{display:grid;grid-template-columns:1fr 1fr;gap:16px}.deux>*{min-width:0}
table{border-collapse:collapse;width:100%;font-size:9pt;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:4.5px 7px;border-bottom:1px solid #dfe4dc;vertical-align:top}th{font-weight:600;color:#3c443b}thead th{border-bottom:1.5px solid #8d978a}tr{break-inside:avoid}.serre td,.serre th{padding-top:2px;padding-bottom:2px}
.pt{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}.barre{display:flex;gap:2px;height:22px;margin:4px 0}.barre div{display:flex;align-items:center;justify-content:center;font-size:8.5pt;font-weight:600;min-width:0;border-radius:3px}
.leg{font-size:8.5pt;color:#3c443b;display:flex;flex-wrap:wrap;gap:4px 14px;margin-bottom:6px}.leg i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:5px}.nm,.vide{color:#6a7467}.alerte{background:#f6f1e3;padding:10px 13px;border-radius:6px;margin:12px 0}.alerte p:last-child{margin:0}
.fiche{break-inside:avoid;border-top:1.5px solid #8d978a;padding-top:8px;margin-top:16px;display:grid;grid-template-columns:36% 1fr;gap:4px 18px}.fiche h3{grid-column:1/-1;margin:0;font-size:13pt}.val{columns:2;column-gap:16px;font-size:8.3pt;font-variant-numeric:tabular-nums}.val div{break-inside:avoid;display:flex;justify-content:space-between;gap:8px;border-bottom:1px solid #dfe4dc;padding:3px 0}.val b{font-weight:600;text-align:right;white-space:nowrap}.val b.nm{font-weight:400}.fiche .com{font-size:9.3pt;margin-top:6px}svg{display:block}.petit{font-size:8.5pt}"""


def cmd_rapport(a):
    d, m, ev, po, pos, S = calculer(a.dossier)
    T = json.loads((d / "textes.json").read_text(encoding="utf-8")) if (d / "textes.json").exists() else {}
    ids = {e["id"] for e in ev}
    for x in re.findall(r"\bE\d+\b", json.dumps(T, ensure_ascii=False)):
        exiger(x in ids, f"textes.json cite {x}, absent de evenements.csv")
    couleurs(m)
    nom, k = {e: html.escape(m["equipes"][e]["nom"]) for e in EQ}, S["couverture"]
    pt = lambda e: f'<i class="pt" style="background:{COUL[e]}"></i>'
    o = [f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>{html.escape(m["titre"] or "Rapport statistique")}</title><style>{CSS}</style></head><body>']
    o.append(f'<h1>{html.escape(m["titre"] or "Rapport statistique")}</h1><p class="sous">{html.escape(T.get("sous_titre", ""))}</p>')
    act = f"{d1(k['actions_s'])} s de jeu codées" if k["actions_s"] else "durée codée non déclarée, comptes minimums"
    o.append(f'<div class="alerte"><p><b>Ce que couvre ce rapport :</b> {act}, {k["actions"]} actions, positions suivies sur {d1(k["positions_s"])} s au plus par joueur.</p>{paragraphes(T.get("avertissement"))}</div>')
    if T.get("essentiel"):
        o.append("<h2>L'essentiel</h2>" + liste(T["essentiel"]))
    P = [S["equipes"][e]["possession"] for e in EQ]
    o.append("<h2>Possession</h2>")
    if P[0]["pct"] is not None:
        o.append(barre([(nom[e], p["pct"], COUL[e], "#fff") for e, p in zip(EQ, P)]) + '<div class="leg">' + "".join(f'<span><i style="background:{COUL[e]}"></i>{nom[e]} {txt(S["equipes"][e], "possession", m)}</span>' for e in EQ) + f'<span>Ballon disputé ou libre : {d1(P[0]["sans_controle_s"])} s, non comptées</span></div>')
    else:
        o.append(f'<p class="nm">{txt(S["equipes"]["nous"], "possession", m)}</p>')
    o.append('<h2 class="page">Tableau des deux équipes</h2><table><thead><tr><th>Mesure</th>' + "".join(f"<th>{pt(e)}{nom[e]}</th>" for e in EQ) + "</tr></thead>")
    for c, n in LIGNES:
        n = n + {"passes_longues": f" (plus de {m['regles']['passe_longue_m']:g} m)", "passes_courtes": f" ({m['regles']['passe_longue_m']:g} m ou moins)", "sprints": f" ({m['regles']['sprint_kmh']:g} km/h ou plus)"}.get(c, "")
        v = [html.escape(txt(S["equipes"][e], c, m)) for e in EQ]
        o.append(f"<tr><th>{html.escape(n)}</th>" + "".join(f'<td{" class=nm" if "non mesurable" in x else ""}>{x}</td>' for x in v) + "</tr>")
    o.append("</table>")
    for e in EQ:
        s = S["equipes"][e]
        o.append(f'<h2 class="page">{pt(e)}{nom[e]}</h2>{paragraphes(T.get("equipes", {}).get(e))}')
        A = [a for k, a in pos.items() if k[0] == e and not gardien(m, k)]
        o.append('<div class="deux"><div><h3>Hauteurs moyennes, depuis son but</h3>' + carte_hauteurs(m, e, s) + "</div><div><h3>Carte de chaleur des joueurs de champ</h3>" + (thermique(m, e, A) if A else '<p class="nm">Non mesurable</p>') + "</div></div>")
        o.append("<h3>Occupation du terrain par les joueurs</h3>" + tiers_html(e, s["tiers"]))
        if s["passes"] + s["centres"]:
            o.append(f'<h3>Passes et centres localisés</h3><div style="width:72%">{carte_passes(m, e, ev, pos)}</div><div class="leg"><span><i style="background:{COUL[e]}"></i>réussi</span><span><i style="background:#3c443b"></i>raté ou non visible, en pointillé</span></div>')
        else:
            o.append('<h3>Passes et centres</h3><p class="nm">Aucune passe codée pour cette équipe.</p>')
    # ---- joueurs
    J = S["joueurs"]
    prem = True
    for e in EQ:
        F = [j for j in J if j["equipe"] == e and (j["identifie"] or j["role"])]
        for j in F:
            if prem:
                o.append('<h2 class="page">Fiches individuelles</h2><p class="sous">Joueurs dont le numéro est lu, ou à défaut le poste. Chaque valeur porte sur le temps suivi, pas sur le match.</p>')
                prem = False
            a = pos.get((e, j["joueur"]))
            o.append(f'<div class="fiche"><h3>{pt(e)}{nom[e]} · {html.escape(nom_joueur(j))}</h3><div>' + (thermique(m, e, [a]) + tiers_html(e, j["tiers"]) if a is not None else '<p class="nm">Positions non suivies</p>'))
            o.append(f'<div class="com">{paragraphes(T.get("joueurs", {}).get(e + ":" + j["joueur"]))}</div></div><div class="val">')
            for c, n in INDIV:
                if c in ("tiers", "tirs_contres") or (c in ("tirs_cadres", "tirs_non_cadres") and not j["tirs"]):
                    continue
                v = txt(j, c, m)
                o.append(f'<div><span>{html.escape(n)}</span><b{" class=nm" if "non mes" in v else ""}>{html.escape(v)}</b></div>')
            o.append("</div></div>")
    N = [j for j in J if not j["identifie"] and not j["role"]]
    if N:
        o.append('<h2 class="page">Joueurs sans numéro lu</h2><p class="sous">Suivis et comptés dans les totaux de leur équipe, sans être identifiés.</p><table class="serre"><thead><tr><th>Joueur</th><th>Suivi</th><th>Position moyenne</th><th>Distance</th><th>Passes réussies</th><th>Duels gagnés</th><th>Récup.</th></tr></thead>')
        for j in N:
            o.append(f"<tr><th>{pt(j['equipe'])}{nom[j['equipe']]} · {html.escape(j['role'] or j['joueur'])}</th>" + "".join(f"<td>{html.escape(txt(j, c, m))}</td>" for c in ("duree_suivie_s", "hauteur_moyenne", "distance_m", "passes_reussies", "duels_gagnes", "recuperations")) + "</tr>")
        o.append("</table>")
    r = m["regles"]
    if T.get("questions"):
        o.append("<h2>À trancher par l'entraîneur</h2>" + liste(T["questions"]))
    o.append('<h2>Comment lire ces chiffres</h2><div class="petit">' + liste([
        "Possession : temps où une équipe contrôle le ballon, sur le temps où l'une des deux le contrôle.",
        f"Hauteur du bloc : distance moyenne des joueurs de champ à leur propre but, quand au moins {r['bloc_min_joueurs']} sont suivis, sur au moins {r['duree_min_s']:g} s.",
        "Hauteur de possession : distance à son but du point de départ des passes, centres et tirs. Hauteur de récupération : même mesure au moment où l'équipe reprend le ballon.",
        f"Passe longue : plus de {r['passe_longue_m']:g} m. Vers l'avant ou l'arrière : au moins {r['sens_passe_m']:g} m gagnés ou perdus ; entre les deux, latérale.",
        f"Sprint : {r['sprint_kmh']:g} km/h ou plus sans interruption pendant {r['sprint_s']:g} s. Une vitesse maximale moyenne proche de ce seuil peut donc ne donner aucun sprint.",
        "Duel : deux adversaires au contact, ballon jouable par les deux.",
        "Distances et vitesses issues du suivi vidéo : estimations, à ne pas comparer à un GPS." if any("vidéo" in (j["source_physique"] or "") for j in J) else "Données physiques : source indiquée dans physique.csv.",
        f"Pas de pourcentage sous {r['pourcentage_min']} cas : l'effectif est donné brut. « Non mesurable » n'est pas zéro."] + T.get("limites", [])) + "</div></body></html>")
    h = d / "rapport.html"
    h.write_text("".join(o), encoding="utf-8")
    print(h)
    nav = next((x for x in ("/opt/pw-browsers/chromium", shutil.which("chromium"), shutil.which("google-chrome"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if x and os.path.exists(x)), None)
    if nav:
        with tempfile.TemporaryDirectory() as t:
            q = subprocess.run([nav, "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={t}", "--no-pdf-header-footer", f"--print-to-pdf={d / 'rapport.pdf'}", h.resolve().as_uri()], capture_output=True, text=True, timeout=90)
        exiger((d / "rapport.pdf").exists(), f"PDF non créé : {q.stderr[-300:]}")
        print(d / "rapport.pdf")
    else:
        print("Chromium absent : ouvrir rapport.html et l'imprimer en PDF.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    for c in ("nouveau", "calculer", "rapport"):
        s.add_parser(c).add_argument("dossier")
    q = s.add_parser("positions")
    q.add_argument("dossier")
    q.add_argument("suivis", nargs="+", help="dossier d'habillage, suivi de @decalage en secondes si besoin")
    q.add_argument("--pas", type=int, default=2, help="une image sur N (25 images par seconde)")
    a = p.parse_args(argv)
    try:
        globals()["cmd_" + a.cmd](a)
    except (Erreur, KeyError) as e:
        print("ERREUR :", f"champ manquant : {e}" if isinstance(e, KeyError) else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
