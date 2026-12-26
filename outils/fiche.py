#!/usr/bin/env python3
"""Fiches illustrées : un joueur, une équipe, un mois. Page HTML et PDF, sans autre donnée que celles déjà calculées.

  statut  DOSSIER                    notre équipe ou une autre ? à lancer avant toute rédaction
  joueur  DOSSIER nous:6             fiche d'un joueur sur un match (--public staff|joueur)
  equipe  DOSSIER                    les deux équipes face à face
  mois    J07|tous 2027-01           évolution d'un de NOS joueurs, depuis la mémoire longue (--public staff|joueur)
  effectif                           joueurs connus de notre équipe

Textes écrits par le rédacteur, facultatifs : DOSSIER/fiches/textes.json, clés "nous:6" ou "equipe" ; pour un mois, prive/joueurs/J07/mois-2027-01.json.
Champs : accroche (texte), essentiel, forces, axes, limites (listes), question, objectif (textes).
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import boucle as B
import moteur as M

RACINE = Path(__file__).resolve().parent.parent
Erreur, exiger = B.Erreur, B.exiger
CHAMPS = {"accroche": str, "essentiel": list, "forces": list, "axes": list, "limites": list, "question": str, "objectif": str}
BLOC = (35., 45.)  # hauteur moyenne du bloc adverse, en mètres : bas, médian, haut. Convention proposée.
PEU = 20  # ballons joués sous lesquels la fiche s'intitule « premières observations »
# famille, [(clé, nom court)]
PROFIL = [("Avec ballon", [("touches", "Actions et réceptions"), ("successful_passes", "Passes réussies"), ("offers_received", "Ballons reçus")]),
          ("Progression", [("progressive_passes", "Passes progressives"), ("line_breaking_passes", "Lignes cassées"), ("progressive_carries", "Conduites progressives")]),
          ("Défense", [("ball_recoveries", "Récupérations"), ("interceptions", "Interceptions"), ("pressures", "Pressions")]),
          ("Attaque", [("total_shots", "Tirs"), ("key_passes", "Passes avant tir"), ("box_touches", "Ballons dans la surface")])]
# nom, mode, clés, sens (1 : plus haut souhaitable, -1 : plus bas, 0 : à lire avec le contexte)
SUIVI = [("Actions et réceptions", "90", ["touches"], 0), ("Passes réussies (%)", "part", ["successful_passes", "total_passes"], 0), ("Passes progressives", "90", ["progressive_passes"], 1), ("Lignes cassées", "90", ["line_breaking_passes"], 1),
         ("Récupérations", "90", ["ball_recoveries"], 1), ("Pertes", "90", ["turnovers"], -1), ("Pressions", "90", ["pressures"], 0), ("Tirs et passes avant tir", "90", ["total_shots", "key_passes"], 1), ("Distance par minute (m)", "brut", ["distance_per_minute"], 0)]
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def lire_match(d):
    f = Path(d) / "match.json"
    exiger(f.exists(), f"{f} absent")
    return json.loads(f.read_text(encoding="utf-8"))


def textes(f, cle=None, ids=None):
    f = Path(f)
    if not f.exists():
        return {}
    T = json.loads(f.read_text(encoding="utf-8"))
    T = T.get(cle, {}) if cle else T
    for k, v in T.items():
        exiger(k in CHAMPS, f"{f.name} : champ inconnu {k!r}")
        exiger(isinstance(v, CHAMPS[k]) and (isinstance(v, str) or all(isinstance(q, str) for q in v)), f"{f.name} : {k} mal formé")
    if ids is not None:
        for q in re.findall(r"\[(E\d+)\]", json.dumps(T, ensure_ascii=False)):
            exiger(q in ids, f"{f.name} cite {q}, absent de evenements.csv")
    return T


def nb(v, d=1):
    if v is None:
        return "–"
    return f"{v:.{0 if float(v).is_integer() else d}f}".replace(".", ",")


CSS = """@page{size:A4;margin:9mm 0 8mm}@page:first{margin-top:0}@media print{body{background:#fff!important}.page{min-height:0!important}}.col{display:grid;gap:5mm;align-content:start;min-width:0}*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}body{margin:0;background:#e9ecf0;color:#1b2330;font:13px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}
.page{width:210mm;max-width:100%;min-height:296mm;margin:0 auto;background:#fff;break-after:page}.page:last-of-type{break-after:auto}.tete{background:var(--c);color:#fff;padding:6mm 11mm 5mm;display:flex;gap:7mm;align-items:center}.num{font-size:52px;font-weight:800;line-height:1;letter-spacing:-2px;min-width:24mm;text-align:center}
.tete h1{font-size:25px;line-height:1.15;margin:0;font-weight:750}.tete p{margin:3px 0 0;font-size:13px}.corps{padding:5mm 11mm 6mm;display:grid;gap:4mm}.alerte{background:#fff4d6;border-radius:6px;padding:7px 11px;font-size:12.5px}.accroche{font-size:17px;line-height:1.35;font-weight:600;margin:0;max-width:62ch}
.cles{display:grid;grid-template-columns:repeat(5,1fr);gap:3mm}.cle{background:#f3f5f8;border-radius:8px;padding:9px 11px}.cle b{display:block;font-size:25px;line-height:1.1;font-weight:750}.cle small{font-size:10.5px;color:#4d5766}.cle span{display:block;font-size:12px;margin-top:2px}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:5mm 6mm;align-items:start}.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm 5mm}.fig{break-inside:avoid;min-width:0}.fig h2,.txt h2{font-size:14.5px;margin:0 0 1px}.fig p{margin:0 0 5px;color:#4d5766;font-size:11px}svg{width:100%;height:auto;display:block}svg text{font-family:inherit}
.txt{border-radius:8px;padding:9px 13px;background:#f3f5f8;break-inside:avoid}.txt ul{margin:4px 0 0;padding-left:16px}.txt li{margin:3px 0}.txt p{margin:4px 0 0}.leg{display:flex;flex-wrap:wrap;gap:2px 12px;font-size:11px;color:#4d5766;margin-bottom:3px}.leg i{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.vide{padding:16px;color:#4d5766;text-align:center;border:1px dashed #c5ccd5;border-radius:6px;font-size:12px}.pied{font-size:10.5px;color:#4d5766;border-top:1px solid #dfe3e8;padding-top:3mm}.pied p{margin:0 0 3px}table{border-collapse:collapse;width:100%;font-size:11.5px}th,td{text-align:left;padding:4px 6px;border-bottom:1px solid #e3e7ec}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
.val{font-size:21px;font-weight:750;line-height:1.1}.etat{font-size:11px;font-weight:600}@media(max-width:700px){.cles{grid-template-columns:1fr 1fr}.g2,.g3{grid-template-columns:1fr}.tete{flex-wrap:wrap}.corps{padding:16px}.defile{overflow-x:auto}}"""


def page(sortie, titre, couleur, corps, F, D=None):
    j = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"), default=lambda q: q.tolist() if hasattr(q, "tolist") else str(q)).replace("</", "<\\/")
    js = "\n".join((RACINE / "modeles" / f).read_text(encoding="utf-8") for f in ("explorateur.js", "fiche.js"))
    sortie = Path(sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    h = sortie.with_suffix(".html")
    h.write_text(f"<!doctype html><html lang=fr><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>{html.escape(titre)}</title><style>:root{{--c:{couleur}}}{CSS}</style><body>{corps}<script>const D={j(D or {})},VUES={{}},F={j(F)};\n{js}\ndessiner()</script></body></html>", encoding="utf-8")
    ch = next((p for p in ("/opt/pw-browsers/chromium", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if Path(p).exists()), None) or shutil.which("google-chrome") or shutil.which("chromium")
    if ch:
        subprocess.run([ch, "--headless", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=5000", f"--print-to-pdf={sortie.with_suffix('.pdf').resolve()}", h.resolve().as_uri()], check=True, capture_output=True, timeout=120)
    print(f"Écrit : {h}" + (" et .pdf" if ch else " (navigateur absent : ouvrir la page et imprimer en PDF)"))


def tete(num, titre, *lignes):
    return f"<div class=tete>{f'<div class=num>{html.escape(num)}</div>' if num else ''}<div><h1>{html.escape(titre)}</h1>{''.join(f'<p>{html.escape(q)}</p>' for q in lignes if q)}</div></div>"


def fig(id, titre, note=""):
    return f"<section class=fig><h2>{html.escape(titre)}</h2>{f'<p>{html.escape(note)}</p>' if note else ''}<div data-f='{id}'></div></section>"


def cles(L):
    return "<div class=cles>" + "".join(f"<div class=cle><b>{html.escape(v)}</b><span>{html.escape(n)}</span><small>{html.escape(s)}</small></div>" for v, n, s in L) + "</div>"


def blocs(T, champs):
    N = {"essentiel": "L'essentiel", "forces": "Points forts", "axes": "Axes de progrès", "limites": "Ce que ces images ne disent pas", "question": "Une question pour toi", "objectif": "Objectif"}
    L = [f"<section class=txt><h2>{N[c]}</h2>" + (f"<p>{html.escape(T[c])}</p>" if isinstance(T[c], str) else "<ul>" + "".join(f"<li>{html.escape(q)}</li>" for q in T[c]) + "</ul>") + "</section>" for c in champs if T.get(c)]
    return f"<div class=g2>{''.join(L)}</div>" if L else ""


NOTE = "Relevé : actions codées à la main. Estimé : positions suivies dans la vidéo, à ne pas comparer à un GPS."
SOURCE = " Modèles appris sur des adultes professionnels, non vérifiés à notre niveau. Source : StatsBomb Open Data, usage non commercial."


def joueur(d, qui, public="staff"):
    import analytique_rendu as R
    d = Path(d)
    e, j = B.qui(qui)
    x = R._match(d)
    exiger(any((q[0], q[1]) == (e, j) for q in x.liste), f"{qui} absent du match. Joueurs : " + ", ".join(f"{a}:{b}" for a, b, _ in x.liste))
    D = R.donnees(x)
    V = {}
    for o in x.out:
        if o["joueur"] and o["equipe"] == e:
            V.setdefault(o["joueur"], {})[o["cle"]] = o["valeur"]
    v = V.get(j, {})
    minutes = {a: V[a].get("minutes_played") for a in V}
    par_minute = all(minutes[a] for a in V if V[a].get("touches"))
    P = []
    for f, L in PROFIL:
        for k, n in L:
            A = {a: V[a][k] / (minutes[a] if par_minute else 1) for a in V if isinstance(V[a].get(k), (int, float)) and (not par_minute or minutes[a])}
            m = max(A.values(), default=0)
            P.append({"nom": n, "fam": f, "val": None if v.get(k) is None else nb(v[k]), "q": None if j not in A or m <= 0 else 100 * A[j] / m})
    suivi = sum(q is not None for q in D["pos"].get(f"{e}:{j}", [])) * (D["t"][1] - D["t"][0] if len(D["t"]) > 1 else 0)
    n = v.get("touches") or 0
    don, rec = Counter(), Counter()
    for q in x.passes[e]:
        if q["type"] == "passe" and q["resultat"] == "reussi" and q["destinataire"]:
            if q["joueur"] == j:
                don[q["destinataire"]] += 1
            if q["destinataire"] == j:
                rec[q["joueur"]] += 1
    T = textes(d / "fiches/textes.json", qui, {q["id"] for q in x.ev})
    F = {"polaire": P, "e": e, "j": j, "partenaires": [[a, don[a], rec[a]] for a, _ in (don + rec).most_common(7)], "couv": x.m.get("evenements_couverts") or [[0, max([q["t"] for q in x.ev] or [1])]]}
    role = next((r for a, b, r in x.liste if (a, b) == (e, j)), "") or ""
    if role:
        import roles
        role = roles.bibliotheque()["roles"].get(role, {}).get("nom", role)
    num = v.get("successful_passes"), v.get("total_passes")
    C = [(nb(v.get("touches")), "actions et réceptions", "relevé"), (f"{nb(num[0])} / {nb(num[1])}", "passes réussies", "relevé"), (nb(v.get("line_breaking_passes")), "lignes cassées", "estimé"), (nb(v.get("ball_recoveries")), "récupérations", "relevé"), (nb(v.get("distance_per_minute"), 0), "mètres par minute", "estimé")]
    peu = n < PEU
    import statistiques as st
    corps = tete(j, st.noms(x.m).get(f"{e}:{j}", (("N° " if j.isdigit() else "") + j,))[0] + (f", {role}" if role else ""), D["eq"][e], x.m.get("titre", ""), f"{nb(minutes[j], 0)} min jouées et codées" if minutes.get(j) else f"{suivi / 60:.1f} min suivies à l'image".replace(".", ","))
    corps += "<div class=corps>"
    if peu:
        corps += f"<div class=alerte><b>Premières observations.</b> {nb(n)} ballons joués dans l'extrait : assez pour décrire, pas pour évaluer.</div>"
    if T.get("accroche"):
        corps += f"<p class=accroche>{html.escape(T['accroche'])}</p>"
    corps += cles(C)
    corps += blocs(T, ["essentiel"])
    corps += "<div class=g2><div class=col>" + fig("polaire", "Son match en un coup d'œil", f"Bord du cercle : la plus haute valeur de l'équipe dans ce match{', à temps de jeu égal' if par_minute else ''}. Ce n'est pas une note." + (" Temps de jeu inégaux possibles." if not par_minute else "")) + fig("chaleur", "Où se situe son jeu", "Plus foncé : plus de temps passé. Estimé par la vidéo.") + "</div>"
    corps += "<div class=col>" + fig("carte", "Ses ballons", "L'équipe attaque vers la droite. Pointillés : passe ratée.") + fig("reseau", "Ses relations", "Passes réussies avec chaque partenaire.") + "</div></div>"
    corps += "<div class=g2 style='break-before:page'>" + fig("rythme", "Ses ballons au fil du match", "Ballons joués par tranche de temps codé.") + fig("rose", "Direction de ses passes") + "</div>"
    corps += blocs(T, ["forces", "axes", "question", "objectif"] if public == "joueur" else ["forces", "axes", "objectif", "limites"])
    corps += f"<div class=pied><p>{NOTE}</p>" + ("" if public == "joueur" else "<p>Une passe peut être réussie sans être le bon choix, et l'inverse : les séquences se revoient en vidéo.</p>") + "</div></div>"
    page(d / "fiches" / f"{e}-{re.sub(r'[^A-Za-z0-9]', '_', j)}{'-joueur' if public == 'joueur' else ''}", f"Fiche {j}", D["coul"][e], f"<div class=page>{corps}</div>", F, D)
    return F


def phases(x, e):
    """Part du temps de possession face à un bloc haut, médian ou bas, et juste après une récupération. Estimation."""
    a = "adverse" if e == "nous" else "nous"
    bloc = dict((round(t, 2), v) for t, v in [q[:2] for q in x.series.get("centre_x", {}).get(a, [])] if v is not None)
    prises = [p["debut"] for p in x.po if p["equipe"] == e]
    n = Counter()
    for i in x.ech(.5):
        if x.poss[i] != e:
            continue
        t = round(float(x.t[i]), 2)
        h = bloc.get(t) if t in bloc else next((bloc[q] for q in bloc if abs(q - t) < .3), None)
        if any(0 <= t - p < 5 and p > .5 for p in prises):
            n["Juste après récupération"] += 1
        elif h is not None:
            n["Face à un bloc " + ("haut" if h >= BLOC[1] else "médian" if h >= BLOC[0] else "bas")] += 1
        else:
            n["Bloc adverse non lisible"] += 1
    s = sum(n.values())
    return {k: 100 * v / s for k, v in n.items()} if s else {}, s * x.pas_s


def equipe(d):
    import analytique_rendu as R
    d = Path(d)
    x = R._match(d)
    D = R.donnees(x)
    V = {(o["equipe"], o["cle"]): o["valeur"] for o in x.out if not o["joueur"]}
    L = [("Possession (%)", "possession_percentage"), ("Passes réussies", "successful_passes"), ("Passes progressives", "progressive_passes"), ("Lignes cassées", "line_breaking_passes"), ("Entrées dernier tiers", "final_third_entries"), ("Tirs", "total_shots"), ("xG", "expected_goals_xg"), ("Récupérations", "recoveries"), ("Pressions", "pressures"), ("Largeur (m)", "team_width"), ("Hauteur de la dernière ligne (m)", "defensive_line_height")]
    f = lambda k: [V.get((e, k)) if isinstance(V.get((e, k)), (int, float)) else None for e in B_EQ]
    miroir = [[n, *f(k)] for n, k in L if all(q is not None for q in f(k))]  # une seule équipe mesurée : pas de comparaison
    ph = {e: phases(x, e) for e in B_EQ}
    N = ["Face à un bloc haut", "Face à un bloc médian", "Face à un bloc bas", "Juste après récupération", "Bloc adverse non lisible"]
    zones = {}
    for e in B_EQ:
        z = np.zeros((3, 3))
        for q in D["E"]:
            if q["e"] == e and "touche" in q["f"] and "reception" not in q["f"]:
                z[min(2, max(0, int(q["a"][1] // (M.Y / 3))))][min(2, max(0, int(q["a"][0] // 35)))] += 1
        zones[e] = {"n": int(z.sum()), "z": (100 * z / z.sum()).round(1).tolist() if z.sum() else None}
    q30 = lambda e, k: ph[e][0].get(k, 0) if ph[e][1] >= 30 else None  # sous 30 s de ballon, une répartition ne veut rien dire
    ind = x.m.get("individuel", list(B_EQ))
    if "individuel" in x.m:  # seuls les numéros lus de ces équipes ont une place
        import statistiques as st
        D["pos"] = {k: q for k, q in D["pos"].items() if st.montre(x.m, *k.split(":", 1))}
        D["J"] = {e: [n for n in N_ if st.montre(x.m, e, n)] for e, N_ in D["J"].items()}
    F = {"miroir": miroir, "phases": [[k, q30("nous", k), q30("adverse", k)] for k in N if any(k in ph[e][0] for e in B_EQ)], "zones": zones}
    T = textes(d / "fiches/textes.json", "equipe", {q["id"] for q in x.ev})
    note = " ; ".join(f"{D['eq'][e]} : {ph[e][1]:.0f} s de ballon" for e in B_EQ)
    corps = tete("", x.m.get("titre", ""), f"{x.t[-1] / 60 if len(x.t) else 0:.1f} min, {len(x.ev)} actions codées".replace(".", ",")) + "<div class=corps>"
    if len(x.ev) < 200:
        corps += f"<div class=alerte><b>Extrait court.</b> {len(x.ev)} actions codées : ces schémas décrivent l'extrait, pas les équipes.</div>"
    if T.get("accroche"):
        corps += f"<p class=accroche>{html.escape(T['accroche'])}</p>"
    corps += "<div class=g2>" + fig("miroir", "Face à face") + fig("phases", "Le ballon, face à quel bloc ?", f"Part du temps de possession, estimée. {note}. Bloc haut : centre à {BLOC[1]:.0f} m ou plus de son but ; bas : moins de {BLOC[0]:.0f} m.") + "</div>"
    corps += blocs(T, ["essentiel", "axes"])
    import statistiques as st
    vus = [(int(k.split(":")[1]), v[1]) for k, v in st.noms(x.m).items() if k.split(":")[0] in ind and k.split(":")[1].isdigit()]
    legende_noms = f"<p>{' · '.join(f'{n} {html.escape(v)}' for n, v in sorted(vus))}</p>" if vus else ""
    for id, t, s in (("places", "Places moyennes", "Place moyenne de chaque joueur suivi, estimée par la vidéo. « ? » : numéro non lu ; un même joueur peut alors apparaître deux fois."), ("zones", "Où se jouent les ballons", "Part des actions par zone. L'équipe attaque vers la droite."), ("lignes", "Passes qui cassent une ligne", "Estimé par les positions adverses."), ("reseaux", "Réseau de passes", "")):
        corps += f"<section class=fig><h2>{t}</h2>{f'<p>{s}</p>' if s else ''}<div class=g2>{''.join(f"<div data-f='{id}' data-e={e}></div>" for e in B_EQ if e in ind or id not in ('places', 'reseaux'))}</div>{legende_noms if id in ('places', 'reseaux') else ''}</section>"
    corps += blocs(T, ["forces", "objectif", "limites"]) + f"<div class=pied><p>{NOTE}{SOURCE if any(q[0] == 'xG' for q in miroir) else ''}</p></div></div>"
    page(d / "fiches/equipes", x.m.get("titre", "Équipes"), "#1b2330", f"<div class=page>{corps}</div>", F, D)
    return F


B_EQ = ("nous", "adverse")


def valeur(m, mode, ks, minutes):
    """m : {clé: valeur}. None si une donnée manque : jamais zéro à la place."""
    L = [m.get(k) for k in ks]
    if any(q is None for q in L):
        return None
    if mode == "part":
        return 100 * L[0] / L[1] if L[1] >= 10 else None
    return sum(L) * 90 / minutes if mode == "90" else L[0]


def lire_mois(c, id, mois):
    """Matchs du joueur jusqu'à la fin du mois, même saison, mêmes règles de calcul que le dernier match du mois."""
    exiger(re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", mois), f"mois attendu AAAA-MM : {mois!r}")
    L = c.execute("SELECT * FROM matchs WHERE id IN (SELECT match FROM mesures WHERE equipe='nous' AND joueur=?) AND substr(date,1,7)<=? ORDER BY date,id", (id, mois)).fetchall()
    exiger(any(q["date"][:7] == mois for q in L), f"{id} : aucun match enregistré en {mois}")
    ref, out, ecartes = [q for q in L if q["date"][:7] == mois][-1], [], []
    for q in L:
        if q["saison"] != ref["saison"]:
            continue
        m = {r["cle"]: r["valeur"] for r in c.execute("SELECT cle,valeur FROM mesures WHERE match=? AND equipe='nous' AND joueur=? AND valeur IS NOT NULL", (q["id"], id))}
        mn = m.get("minutes_played")
        r = "minutes jouées non renseignées" if not mn else "moins de 45 minutes codées" if mn < 45 else "règles ou version de calcul différentes" if (q["regles"], q["version"]) != (ref["regles"], ref["version"]) else ""
        o = {"id": q["id"], "date": q["date"], "adversaire": q["adversaire"] or "", "score": q["score"] or "", "minutes": mn, "mois": q["date"][:7] == mois, "ecarte": r}
        z = c.execute("SELECT repere FROM postes WHERE match=? AND joueur=?", (q["id"], id)).fetchone()
        o["pfpi"], o["repere"] = m.get("pfpi"), z["repere"] if z else None
        o["v"] = [None if r else valeur(m, mode, ks, mn) for _, mode, ks, _ in SUIVI]
        (ecartes if r else out).append(o)
    return out, ecartes


def verdict(avant, mois, sens):
    if min(len(avant), len(mois)) < B.MINI:
        return "trop tôt pour comparer", 0
    s = B.distinct(avant, mois)
    if not s:
        return "stable", 0
    return ("en hausse" if s > 0 else "en baisse"), s * sens


def mois(c, id, m, public="staff", sortie=None):
    J = B.effectif()["joueurs"]
    exiger(id in J, f"{id} absent de prive/referentiel/mon-equipe.json")
    R, E = lire_mois(c, id, m)
    S = []
    moy = lambda L: sum(L) / len(L) if L else None
    for i, (nom, mode, _, sens) in enumerate(SUIVI):
        P = [[q["date"], q["v"][i], q["mois"], q["adversaire"]] for q in R if q["v"][i] is not None]
        a, b = [p[1] for p in P if not p[2]], [p[1] for p in P if p[2]]
        t, g = verdict(a, b, sens)
        S.append({"nom": nom, "mode": mode, "points": P, "avant": moy(a), "mois": moy(b), "etat": t if b else "non mesuré ce mois-ci", "sens": g, "na": len(a), "nb": len(b), "max": max([p[1] for p in P], default=0)})
    F = {"suivi": S, "polaire": [{"nom": s["nom"], "fam": f, "val": None if s["mois"] is None else nb(s["mois"]), "q": None if s["mois"] is None or s["max"] <= 0 else 100 * s["mois"] / s["max"]} for s, f in zip(S, ["Avec ballon", "Avec ballon", "Progression", "Progression", "Défense", None, "Défense", "Attaque", None]) if f]}
    N = [q for q in R if q["pfpi"] is not None]
    if N and public == "staff":  # la note reste au staff ; seules les notes calculées avec le même repère se comparent
        N = [q for q in N if q["repere"] == N[-1]["repere"]]
        a, b = [q["pfpi"] for q in N if not q["mois"]], [q["pfpi"] for q in N if q["mois"]]
        t, g = verdict(a, b, 1)
        if g and abs(moy(b) - moy(a)) < 1:  # deux moyennes de trois matchs diffèrent d'environ un point par le seul hasard
            t, g = "écart sous un point", 0
        F["suivi"] = [{"nom": "PFPI, note sur 10", "mode": "brut", "points": [[q["date"], q["pfpi"], q["mois"], q["adversaire"]] for q in N], "avant": moy(a), "mois": moy(b), "etat": t if b else "pas de note ce mois-ci", "sens": g, "na": len(a), "nb": len(b), "max": 10}] + S
    a, k = m.split("-")
    dossier = Path(sortie) if sortie else RACINE / "prive/joueurs" / id
    T = textes(dossier / f"mois-{m}.json")
    p = J[id]
    dm = [q for q in R + E if q["mois"]]
    ret = [q for q in R if q["mois"]]
    corps = tete(str(p.get("numero", "")), p.get("nom") or id, p.get("poste", ""), f"Bilan de {MOIS[int(k) - 1]} {a}", f"{len(dm)} match{'s' * (len(dm) > 1)}, {nb(sum(q['minutes'] or 0 for q in dm), 0)} minutes codées") + "<div class=corps>"
    if len(ret) < B.MINI:
        corps += f"<div class=alerte><b>{len(ret)} match{'s' * (len(ret) > 1)} comparable{'s' * (len(ret) > 1)} ce mois-ci.</b> Il en faut {B.MINI} ce mois-ci et {B.MINI} avant pour parler d'évolution. Les courbes décrivent, elles ne concluent pas.</div>"
    if T.get("accroche"):
        corps += f"<p class=accroche>{html.escape(T['accroche'])}</p>"
    corps += "<div class=g2>" + fig("polaire", "Le mois en un coup d'œil", "Bord du cercle : son propre meilleur match de la saison. Aucune comparaison avec un coéquipier.") + "<div>" + (blocs(T, ["essentiel", "forces", "axes"]).replace("class=g2", "style='display:grid;gap:10px'") or "<div class=vide>Texte du rédacteur à venir.</div>") + "</div></div>"
    corps += "<section><div class=fig><h2>Match après match</h2><p>Plein : ce mois-ci. Vide : avant. Tirets : sa moyenne d'avant. Volumes ramenés à 90 minutes.</p></div><div class=g3 data-f=suivi></div></section>"
    corps += "<section class=fig><h2>Les matchs du mois</h2><div class=defile><table><tr><th>Date<th>Adversaire<th class=n>Score<th class=n>Minutes<th>Dans la comparaison</tr>" + "".join(f"<tr><td>{q['date'][8:]}/{q['date'][5:7]}<td>{html.escape(q['adversaire'])}<td class=n>{html.escape(q['score'])}<td class=n>{nb(q['minutes'], 0)}<td>{html.escape('non : ' + q['ecarte'] if q['ecarte'] else 'oui')}</tr>" for q in sorted(dm, key=lambda q: q["date"])) + "</table></div></section>"
    O = c.execute("SELECT * FROM objectifs WHERE equipe='nous' AND joueur=?", (id,)).fetchall()
    if O:
        corps += "<section class=txt><h2>Objectifs suivis</h2><ul>" + "".join(f"<li>{html.escape(o['texte'])} ({html.escape(o['statut'])})</li>" for o in O) + "</ul></section>"
    corps += blocs(T, ["objectif", "question"] if public == "joueur" else ["objectif", "limites"])
    corps += f"<div class=pied><p>{NOTE}</p><p>L'adversaire, le score, le poste et les partenaires changent d'un match à l'autre : une évolution se vérifie en vidéo avant d'être expliquée.</p></div></div>"
    page(dossier / f"mois-{m}{'-joueur' if public == 'joueur' else ''}", f"{p.get('nom') or id}, {MOIS[int(k) - 1]} {a}", p.get("couleur") or B.effectif().get("couleur") or "#1f4f8f", f"<div class=page>{corps}</div>", F)
    return F


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", default=B.BASE, type=Path)
    s = p.add_subparsers(dest="cmd", required=True)
    for n, L in (("statut", ["dossier"]), ("joueur", ["dossier", "joueur"]), ("equipe", ["dossier"]), ("mois", ["joueur", "mois"]), ("effectif", [])):
        q = s.add_parser(n)
        for a in L:
            q.add_argument(a)
        if n in ("joueur", "mois"):
            q.add_argument("--public", choices=["staff", "joueur"], default="staff")
    a = p.parse_args(argv)
    try:
        if a.cmd == "statut":
            print("NOTRE ÉQUIPE : fiches, mémoire longue, bilan mensuel." if B.mon_equipe(a.dossier) else "AUTRE ÉQUIPE : rapport isolé. Rien n'entre dans la mémoire de nos joueurs.")
        elif a.cmd == "effectif":
            for k, v in B.effectif()["joueurs"].items():
                print(k, v.get("numero", ""), v.get("poste", ""))
        elif a.cmd == "joueur":
            joueur(a.dossier, a.joueur, a.public)
        elif a.cmd == "equipe":
            equipe(a.dossier)
        else:
            c = B.ouvrir(a.base)
            try:
                L = list(B.effectif()["joueurs"]) if a.joueur == "tous" else [a.joueur]
                faits = 0
                for k in L:
                    try:
                        mois(c, k, a.mois, a.public)
                        faits += 1
                    except Erreur as e:
                        if a.joueur != "tous" or "aucun match" not in str(e):
                            raise
                        print(f"{e}")
                exiger(faits, f"aucun joueur n'a de match enregistré en {a.mois}")
            finally:
                c.close()
    except (ValueError, OSError, Erreur, subprocess.SubprocessError) as e:
        print("ERREUR :", e, file=sys.stderr)
        return 1
    except Exception as e:  # erreurs de lecture des modules de calcul
        if type(e).__name__ != "Erreur":
            raise
        print("ERREUR :", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
