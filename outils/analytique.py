#!/usr/bin/env python3
"""Analyse avancée d'un match, collective et individuelle, à partir du dossier de outils/statistiques.py.

  calculer DOSSIER     analytique.json et analytique.csv : une ligne par mesure, avec sa nature et son effectif
  rapport  DOSSIER     analytique.html et analytique.pdf
  rejeu    DOSSIER     rejeu.html : terrain 2D interactif, espaces et structure image par image

Chaque valeur porte sa nature : annotee, calculee, estimee, modele. Une mesure impossible est « indisponible »,
avec la donnée qui manque. Définitions : METRICS_DICTIONARY. Calculs : outils/moteur.py.
"""
import argparse
import csv
import json
import math
import re
import sys
import unicodedata
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import moteur as M
import statistiques as st

EQ = st.EQ
AUTRE = {"nous": "adverse", "adverse": "nous"}
REGLES = {"rayon_pression_m": 3., "fenetre_transition_s": 5., "fenetres_recuperation_s": [3, 5, 8, 10], "fenetre_contre_attaque_s": 15., "minutes_par90": 45, "zones_vitesse_kmh": [7, 14, 19.8, 25.2],
          "acceleration_ms2": 2.5, "deceleration_ms2": -2.5, "option_probabilite": .7, "course_kmh": 14.4, "fenetres_minutes": [1, 3, 5, 10, 15], "pas_espace_s": 1., "joueurs_mini": 8}
QUALIF = {"pression": {"oui", "non"}, "corps": {"pied_droit", "pied_gauche", "tete", "autre"}, "pied_faible": {"oui", "non"}, "cpa": {"corner", "coup_franc", "coup_franc_direct", "penalty", "touche", "six_metres", "engagement"},
          "haute": {"oui", "non"}, "profondeur": {"oui", "non"}, "retrait": {"oui", "non"}, "touches": None, "lignes": None, "elimines": None, "aerien": {"oui", "non"}, "cadre_y": None, "cadre_z": None, "orientation": {"ouverte", "fermee"},
          "scans_avant": None, "scans_apres": None, "premier_contact": {"nous", "adverse"}, "second_ballon": {"nous", "adverse"}, "grosse_occasion": {"oui", "non"}, "zone_visee": {"oui", "non"}, "marquage": {"zone", "individuel", "mixte"},
          "decisive": {"oui", "non"}, "relais": {"oui", "non"}}
MOMENTS = {"remplacement", "changement_tactique", "carton_rouge", "score_initial"}


def slug(n):
    n = unicodedata.normalize("NFD", n.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", n).strip("_")


class Match:
    def __init__(self, dossier):
        d = Path(dossier)
        # les règles propres à l'analyse avancée vivent dans match.json, clé « analytique »
        self.d, self.m, self.ev, self.po, pos, self.ph = st.charger(d)
        inc = set(self.m.get("analytique", {})) - set(REGLES)
        st.exiger(not inc, f"analytique : règle inconnue {', '.join(inc)}")
        self.r = {**REGLES, **self.m.get("analytique", {})}
        gardiens = {tuple(g.split(":")) for g in self.m.get("gardiens", [])}
        self.gardiens = {k: v for k, v in pos.items() if k in gardiens}
        self.pos = {k: v for k, v in pos.items() if k not in gardiens}
        self.toutes = pos
        ids = {e["id"] for e in self.ev}
        self.q = defaultdict(dict)
        for n, l in enumerate(st.lire(d / "qualificatifs.csv", ["id", "cle", "valeur"], True), 2):
            st.exiger(l["id"] in ids, f"qualificatifs.csv ligne {n} : action {l['id']} inconnue")
            st.exiger(l["cle"] in QUALIF and (QUALIF[l["cle"]] is None or l["valeur"] in QUALIF[l["cle"]]), f"qualificatifs.csv ligne {n} : {l['cle']}={l['valeur']} inconnu")
            self.q[l["id"]][l["cle"]] = l["valeur"] if QUALIF[l["cle"]] else st.nb(l["valeur"], f"qualificatifs.csv ligne {n}")
        self.moments = st.lire(d / "moments.csv", ["t", "type", "equipe", "detail"], True)
        for n, l in enumerate(self.moments, 2):
            st.exiger(l["type"] in MOMENTS, f"moments.csv ligne {n} : type inconnu")
            l["t"] = st.nb(l["t"], f"moments.csv ligne {n}")
        self.out, self.series, self.vus = [], defaultdict(dict), set()
        self.noms = {}
        self.sens, self.cles_q = None, {k for q in self.q.values() for k in q}
        self._temps()
        self._actions()
        self._ballon()

    # ------------------------------------------------------------ sorties
    def note(self, cle, eq, valeur, nature, n=None, joueur="", note=""):
        if valeur is None or (isinstance(valeur, float) and not math.isfinite(valeur)):
            return
        if joueur and not st.montre(self.m, eq, joueur):
            return
        st.exiger((cle, eq, joueur) not in self.vus, f"mesure en double : {cle} {eq} {joueur}")
        self.vus.add((cle, eq, joueur))
        if isinstance(valeur, (float, np.floating)):
            valeur = float(valeur)
            valeur = round(valeur, 4 if abs(valeur) < .1 else 3 if abs(valeur) < 1 else 1 if abs(valeur) >= 20 else 2)
        elif isinstance(valeur, np.integer):
            valeur = int(valeur)
        self.out.append({"cle": cle, "equipe": eq, "joueur": joueur, "valeur": valeur, "nature": nature, "n": None if n is None else int(n), "note": note})

    def part(self, cle, eq, k, n, nature="calculee", joueur="", note=""):
        """Proportion : effectif toujours, pourcentage seulement à partir du seuil."""
        if n:
            pct = n >= self.m["regles"]["pourcentage_min"]
            iv = M.wilson(k, n)
            self.note(cle, eq, 100 * k / n if pct else f"{k} sur {n}", nature, n, joueur, note or (f"{k} sur {n} ; intervalle à 95 % : {100 * iv[0]:.0f} à {100 * iv[1]:.0f} %" if pct else "effectif trop faible pour un pourcentage"))

    # ------------------------------------------------------------ préparation
    def _temps(self):
        t = np.unique(np.concatenate([a[:, 0] for a in self.pos.values()])) if self.pos else np.zeros(0)
        self.t = t
        self.dt = float(np.median(np.diff(t))) if len(t) > 1 else 0.
        self.J = {e: sorted((k[1] for k in self.pos if k[0] == e), key=lambda j: (not j.isdigit(), j)) for e in EQ}
        self.pas_s = max(1, int(round(.5 / self.dt))) * self.dt if self.dt else .5  # pas réel de ech(.5)
        self.P, self.V, self.seg = {}, {}, {}
        for e in EQ:
            P, V = np.full((len(t), len(self.J[e]), 2), np.nan), np.full((len(t), len(self.J[e]), 2), np.nan)
            for j, n in enumerate(self.J[e]):
                a = self.pos[(e, n)]
                P[np.searchsorted(t, a[:, 0]), j] = a[:, 1:]
                S = [z for z in st.morceaux(a)]
                self.seg[(e, n)] = [(z[:, 0], z[:, 1:]) for z in S]
                if (e, n) in self.m["physique_exclus"]:
                    continue
                for z in S:
                    s = M.lisser(z[:, 1:], float(np.median(np.diff(z[:, 0]))))
                    V[np.searchsorted(t, z[:, 0]), j] = np.gradient(s, z[:, 0], axis=0)
            self.P[e], self.V[e] = P, V
        self.poss = np.array([st.possede(self.po, x) or "" for x in t])
        g = np.array([(st.periode(self.m, x) or {"nous_attaque": ""})["nous_attaque"] for x in t])
        self.renv = {"nous": g == "gauche", "adverse": g == "droite"}  # vrai : attaque vers la gauche

    def oriente(self, e, i, P):
        return np.array([M.X, M.Y]) - P if self.renv[e][i] else P

    def cadre(self, e, i, orient=None):
        """Joueurs visibles de l'équipe e à l'instant i, dans le repère de l'équipe orient."""
        P, V = self.P[e][i], self.V[e][i]
        ok = np.isfinite(P[:, 0])
        o = orient or e
        sg = -1 if self.renv[o][i] else 1
        return self.oriente(o, i, P[ok]), V[ok] * sg, [n for n, k in zip(self.J[e], ok) if k]

    def instant(self, t):
        if t is None or not len(self.t):
            return None
        i = int(np.argmin(np.abs(self.t - t)))
        return i if abs(self.t[i] - t) <= .3 else None

    def _actions(self):
        fins = sorted(self.po, key=lambda p: p["debut"])
        self.sequences = [dict(p, i=i, actions=[]) for i, p in enumerate(fins)]
        prec = None
        for e in sorted(self.ev, key=lambda e: (e["t"], e["id"])):
            a, b = st.localiser(e, self.toutes)
            tf = e["t_fin"] or e["t"]
            e["A"] = None if a is None else np.array(st.oriente(self.m, e["equipe"], e["t"], *a))
            e["B"] = None if b is None else np.array(st.oriente(self.m, e["equipe"], tf, *b))
            e["Am"], e["Bm"], e["Q"] = a, b, self.q.get(e["id"], {})
            e["seq"] = next((s for s in self.sequences if s["equipe"] == e["equipe"] and s["debut"] - .3 <= e["t"] <= s["fin"] + .05), None)
            e["actif"] = e["type"] in ("passe", "centre", "tir", "conduite", "dribble")
            if e["seq"] and e["actif"]:
                e["seq"]["actions"].append(e)
            i = self.instant(e["t"])
            e["adv"] = None
            if i is not None:
                Q, _, _ = self.cadre(AUTRE[e["equipe"]], i, e["equipe"])
                e["adv"] = Q if len(Q) >= self.r["joueurs_mini"] else None
            e["xp"] = e["xg"] = e["val"] = e["gain"] = e["vaep"] = None
            if e["type"] in ("passe", "centre") and e["A"] is not None and e["B"] is not None:
                haute = int(e["Q"].get("haute") == "oui")
                pr = int(e["Q"].get("pression") == "oui")
                e["xp"] = float(M.predire("xpasse_positions", M.f_passe_pos(e["A"], e["B"], e["adv"]))[0]) if e["adv"] is not None and not haute and e["type"] == "passe" else float(M.predire("xpasse", M.f_passe(*e["A"], *e["B"], haute, pr))[0])
                e["xp_source"] = "positions" if e["adv"] is not None and not haute and e["type"] == "passe" else "simple"
            if e["type"] in ("passe", "centre", "conduite") and e["resultat"] in ("reussi", "rate") and e["A"] is not None and e["B"] is not None:
                ok = e["resultat"] == "reussi"
                e["gain"] = float(M.xt(*e["B"]) - M.xt(*e["A"])) if ok else 0.
                e["val"] = M.valeur_action(e["A"], e["B"], reussie=ok)
                dur = max(tf - e["t"], .5)
                p0 = prec["A"] if prec is not None and prec["equipe"] == e["equipe"] and prec["A"] is not None and e["t"] - prec["t"] < 15 else e["A"]
                av0, av1 = float(e["A"][0] - p0[0]), float(e["B"][0] - e["A"][0])
                B = e["B"] if ok else np.array([M.X, M.Y]) - e["B"]
                e["vaep"] = float(M.vaep(M.f_etat(*e["A"], int(e["Q"].get("pression") == "oui"), av0, av0 / max(e["t"] - prec["t"], .5) if prec else 0, 1), M.f_etat(*B, 0, av1 if ok else -av1, (av1 if ok else -av1) / dur, int(ok)), [ok])[0])
            if e["type"] == "tir" and e["A"] is not None:
                pen = e["Q"].get("cpa") == "penalty"
                e["penalty"] = pen
                G = None
                if i is not None:
                    G = next((self.oriente(e["equipe"], i, a[np.argmin(np.abs(a[:, 0] - e["t"])), 1:]) for k, a in self.gardiens.items() if k[0] != e["equipe"] and np.abs(a[:, 0] - e["t"]).min() < .3), None)
                e["xg"] = M.xg(*e["A"], int(e["Q"].get("corps") == "tete"), int(e["Q"].get("cpa") == "coup_franc_direct"), int(e["Q"].get("pression") == "oui"), pen, e["adv"] if G is not None else None, G)
            if e["actif"]:
                prec = e
        self.E = {q: [e for e in sorted(self.ev, key=lambda e: e["t"]) if e["equipe"] == q] for q in EQ}
        self.passes = {q: [e for e in self.E[q] if e["type"] == "passe"] for q in EQ}
        self.locp = {q: [e for e in self.E[q] if e["type"] in ("passe", "centre") and e["A"] is not None and e["B"] is not None] for q in EQ}
        self.tirs = {q: [e for e in self.E[q] if e["type"] == "tir"] for q in EQ}
        for q in EQ:
            for e in self.locp[q] + [c for c in self.E[q] if c["type"] == "conduite" and c["A"] is not None and c["B"] is not None]:
                e["prog"] = M.progressif(e["A"], e["B"])
                e["casse"] = int(e["Q"]["lignes"]) if "lignes" in e["Q"] else M.lignes_cassees(e["A"], e["B"], e["adv"]) if e["adv"] is not None else None
                e["pack"] = int(e["Q"]["elimines"]) if "elimines" in e["Q"] else M.elimines(e["A"], e["B"], e["adv"]) if e["adv"] is not None else None

    def _ballon(self):
        """Ballon reconstruit : il suit le porteur suivi entre deux actions, en ligne droite pendant une passe."""
        n = len(self.t)
        self.ball, self.porteur = np.full((n, 2), np.nan), [None] * n
        A = [e for e in sorted(self.ev, key=lambda e: e["t"]) if e["type"] in ("passe", "centre", "tir", "conduite", "dribble", "recuperation")]
        def suivre(k, a, b):
            if k not in self.pos:
                return
            q = self.pos[k]
            j = self.J[k[0]].index(k[1])
            for i in np.flatnonzero((self.t >= a) & (self.t <= b) & np.isfinite(self.P[k[0]][:, j, 0])):
                self.ball[i], self.porteur[i] = self.P[k[0]][i, j], k
        for e, f in zip(A, A[1:] + [None]):
            tf = e["t_fin"] or e["t"]
            if e["type"] in ("passe", "centre") and e["Am"] is not None and e["Bm"] is not None:
                for i in np.flatnonzero((self.t >= e["t"]) & (self.t <= tf)):
                    self.ball[i] = e["Am"] + (e["Bm"] - e["Am"]) * (self.t[i] - e["t"]) / max(tf - e["t"], .01)
            qui = (e["equipe"], e["destinataire"]) if e["type"] == "passe" and e["resultat"] == "reussi" and e["destinataire"] else (e["equipe"], e["joueur"]) if e["type"] in ("recuperation", "conduite", "dribble") else None
            if qui and f and f["equipe"] == qui[0] and f["joueur"] == qui[1] and f["t"] - tf < 20:
                suivre(qui, tf, f["t"])
        self.couverture_ballon = float(np.isfinite(self.ball[:, 0]).mean()) if n else 0.

    def ech(self, pas):
        return range(0, len(self.t), max(1, int(round(pas / self.dt)))) if self.dt else range(0)

    # ------------------------------------------------------------ 1.1 structure et espace
    def structure(self):
        S = {(e, p): [] for e in EQ for p in ("avec", "sans", "tout")}
        for i in self.ech(.5):
            for e in EQ:
                P, _, _ = self.cadre(e, i)
                if len(P) < self.r["joueurs_mini"]:
                    continue
                s = M.structure(P)
                s["t"], s["i"] = self.t[i], i
                S[e, "tout"].append(s)
                p = "avec" if self.poss[i] == e else "sans" if self.poss[i] == AUTRE[e] else None
                if p:
                    S[e, p].append(s)
        self.S = S
        noms = {"largeur": "team_width", "profondeur": "team_length", "surface": "surface_area", "centre_x": "team_centroid", "etirement": "stretch_index", "interligne": "interline_distance", "intraligne": "intraline_distance",
                "ligne_basse": "defensive_line_height", "ligne_haute": "offensive_line_height", "ligne_mediane": "midfield_line_height"}
        for e in EQ:
            tout = S[e, "tout"]
            if len(tout) * self.pas_s < self.m["regles"]["duree_min_s"]:
                continue
            k = f"{len(tout) * self.pas_s:.0f} s, au moins {self.r['joueurs_mini']} joueurs de champ visibles"
            for c, cle in noms.items():
                v = [s[c] for s in tout if c in s]
                if v:
                    self.note(cle, e, float(np.mean(v)), "estimee", len(v), note=k)
                    self.series[c][e] = [(round(float(s["t"]), 1), round(float(s[c]), 1)) for s in tout if c in s]
            sys_ = Counter(s["systeme"] for s in tout if s.get("nettete", 0) > .8)
            if sys_:
                n = sum(sys_.values())
                self.note("formation_detection", e, " ; ".join(f"{a} ({100 * b / n:.0f} %)" for a, b in sys_.most_common(3)), "estimee", n, note="lignes lues sur la seule hauteur des joueurs, sans gardien : une forme instantanée, pas le système annoncé")
                self.series["systeme"][e] = [(round(float(s["t"]), 1), s["systeme"]) for s in tout if "systeme" in s]
            self.note("compactness_index", e, float(np.mean([10 * 100 / s["surface"] for s in tout if s["surface"]])), "estimee", len(tout), note="joueurs de champ pour 100 m² d'enveloppe, ramenés à 10")
            self.note("lateral_balance", e, float(np.mean([s["equilibre_lateral"] for s in tout])), "estimee", len(tout), note="0 : équilibré ; négatif : plus de joueurs à gauche, positif : à droite")
            self.note("vertical_balance", e, float(np.mean([s["centre_x"] - M.X / 2 for s in tout])), "estimee", len(tout), note="mètres entre le centre de l'équipe et la ligne médiane")
            # synchronisation : part de la vitesse collective partagée
            c = []
            for i in self.ech(.5):
                _, V, _ = self.cadre(e, i)
                V = V[np.isfinite(V[:, 0])]
                v = np.hypot(*V.T)
                if len(V) >= 6 and v.mean() > 1:
                    c.append(np.hypot(*V.mean(0)) / v.mean())
            if len(c) >= 10:
                self.note("team_synchronisation", e, float(np.mean(c)), "estimee", len(c), note="1 : tous dans la même direction ; 0 : directions opposées")
            for phase, pre in (("avec", "attacking"), ("sans", "defensive")):
                z = S[e, phase]
                if len(z) * self.pas_s < self.m["regles"]["duree_min_s"]:
                    continue
                self.note(f"{pre}_width", e, float(np.mean([s["largeur"] for s in z])), "estimee", len(z))
                self.note(f"{pre}_depth", e, float(np.mean([s["profondeur"] for s in z])), "estimee", len(z))
                if phase == "sans":
                    self.note("defensive_interline_distance", e, float(np.mean([s["interligne"] for s in z if "interligne" in s])), "estimee", len(z))
                    self.note("defensive_compactness", e, float(np.mean([10 * 100 / s["surface"] for s in z if s["surface"]])), "estimee", len(z))

    def espace(self):
        G = M.mailles(35, 22)
        w = M.xt(G[:, 0], G[:, 1])
        acc = {e: defaultdict(list) for e in EQ}
        ind = {e: defaultdict(list) for e in EQ}
        vor = {e: defaultdict(list) for e in EQ}
        self.carte = {e: np.zeros(len(G)) for e in EQ}
        self.G, nb, self.pc = G, 0, []
        tiers3 = G[:, 0] >= 2 * M.X / 3
        axe = (G[:, 1] > M.COULOIRS[2]) & (G[:, 1] < M.COULOIRS[3])
        for i in self.ech(self.r["pas_espace_s"]):
            A, VA, na = self.cadre("nous", i, "nous")
            B, VB, nbv = self.cadre("adverse", i, "nous")
            if min(len(A), len(B)) < self.r["joueurs_mini"]:
                continue
            bal = self.oriente("nous", i, self.ball[i]) if np.isfinite(self.ball[i, 0]) else None
            c, ca, cb = M.controle(A, VA, B, VB, bal, G)
            nb += 1
            self.pc.append((round(float(self.t[i]), 1), c))
            g2 = lambda v: v[::-1]  # le repère adverse est la rotation de 180° du nôtre
            for e, ce, ci, nn in (("nous", c, ca, na), ("adverse", g2(1 - c), cb[::-1], nbv)):
                self.carte[e] += ce
                acc[e]["tout"].append(ce.mean())
                acc[e]["danger"].append((ce * w).sum() / w.sum())
                acc[e]["tiers"].append(ce[tiers3].mean())
                acc[e]["dom"].append((ce > .5).mean())
                acc[e]["phase"].append(self.poss[i])
                for j, n in enumerate(nn):
                    ind[e][n].append((ci[:, j].mean(), (ci[:, j] * w).sum() / w.sum()))
            aires, _ = M.voronoi(np.concatenate([A, B]), M.mailles(70, 45))
            for n, s in zip(na, aires):
                vor["nous"][n].append(s)
            for n, s in zip(nbv, aires[len(na):]):
                vor["adverse"][n].append(s)
            acc["nous"]["vor"].append(aires[:len(na)].sum())
            acc["adverse"]["vor"].append(aires[len(na):].sum())
        self.ind, self.vor = ind, vor
        if nb < 5:
            self.pc = []
            return
        for e in EQ:
            self.carte[e] /= nb
            a = acc[e]
            nt = f"{nb} instants ; gardiens absents du suivi : zones devant les buts surestimées pour l'attaque" if not self.gardiens else f"{nb} instants"
            self.note("pitch_control", e, 100 * float(np.mean(a["tout"])), "modele", nb, note=nt)
            self.note("dangerous_space_control", e, 100 * float(np.mean(a["danger"])), "modele", nb, note="contrôle pondéré par la menace xT ; " + nt)
            self.note("territorial_dominance", e, 100 * float(np.mean(a["dom"])), "modele", nb, note="part du terrain contrôlée à plus de 50 %")
            self.note("voronoi_area", e, float(np.mean(a["vor"])), "estimee", nb, note="proximité géométrique, pas une probabilité")
            ph = np.array(a["phase"])
            for phase, cle in ((e, "offensive_pitch_control"), (AUTRE[e], "defensive_pitch_control")):
                if (ph == phase).sum() >= 5:
                    self.note(cle, e, 100 * float(np.mean(np.array(a["tout"])[ph == phase])), "modele", (ph == phase).sum())
            self.series["controle"][e] = [(t, round(100 * float(v), 1)) for (t, _), v in zip(self.pc, a["tout"])]

    def zones(self):
        """Occupation des zones, supériorités autour du ballon, côté fort et côté faible."""
        for e in EQ:
            z = defaultdict(list)
            for i in self.ech(.5):
                P, _, _ = self.cadre(e, i)
                Q, _, _ = self.cadre(AUTRE[e], i, e)
                if len(P) < self.r["joueurs_mini"] or len(Q) < self.r["joueurs_mini"]:
                    continue
                avec = self.poss[i] == e
                if avec:
                    c = np.array([M.couloir(y) for y in P[:, 1]])
                    z["demi"].append(np.isin(c, (1, 3)).sum())
                    z["z14"].append(sum(M.dans_zone14(*p) for p in P))
                    z["surface"].append(sum(M.dans_surface(*p) for p in P))
                    dl = np.sort(Q[:, 0])[-1]
                    z["derriere"].append((P[:, 0] > dl).sum())
                if not np.isfinite(self.ball[i, 0]):
                    continue
                b = self.oriente(e, i, self.ball[i])
                sup = int((np.hypot(*(P - b).T) <= 12).sum() - (np.hypot(*(Q - b).T) <= 12).sum())
                if avec:
                    z["sup"].append(sup)
                    fort = b[1] > M.Y / 2
                    z["fort"].append(((P[:, 1] > M.Y / 2) == fort).sum() - ((Q[:, 1] > M.Y / 2) == fort).sum())
                    z["faible"].append((np.abs(P[:, 1] - b[1]) > 27).sum())
                    z["devant"].append((P[:, 0] > b[0] + 1).sum())
                    if b[0] > M.X / 2:
                        z["garde"].append((P[:, 0] < b[0] - 1).sum())
                        z["prev"].append((P[:, 0] < b[0] - 1).sum() - (Q[:, 0] < b[0] - 1).sum())
                elif self.poss[i] == AUTRE[e]:
                    z["dsup"].append(sup)
                    z["derriere_ballon"].append((P[:, 0] < b[0]).sum())
                    if b[0] < M.X * .6:
                        c = (P[:, 1] > M.COULOIRS[2]) & (P[:, 1] < M.COULOIRS[3])
                        z["axe_d"].append((c & (P[:, 0] < b[0])).sum())
                        z["demi_d"].append(sum(M.couloir(p[1]) in (1, 3) and p[0] < b[0] for p in P))
                    z["surface_d"].append(sum(p[0] < 16.5 and M.SURFACE[1] < p[1] < M.SURFACE[2] for p in P))
                    z["z14_d"].append(sum(16.5 < p[0] <= M.X / 3 and M.Y / 3 <= p[1] <= 2 * M.Y / 3 for p in P))
            for c, cle, n in (("demi", "half_space_occupation", ""), ("z14", "zone_14_occupation", ""), ("surface", "box_occupation", ""), ("derriere", "players_behind_defensive_line", "au-delà du dernier joueur de champ adverse, gardien non compté"), ("faible", "weak_side_occupation", "joueurs à plus de 27 m du ballon en largeur"),
                              ("fort", "strong_side_overload", "différence de joueurs dans la moitié du terrain côté ballon"), ("devant", "players_ahead_of_ball", ""), ("garde", "rest_defence", "nos joueurs derrière le ballon, ballon dans le camp adverse"),
                              ("prev", "rest_defence_structure", "nos joueurs moins les adversaires derrière la ligne du ballon"), ("derriere_ballon", "players_behind_ball", "quand l'adversaire a le ballon"), ("axe_d", "protection_of_central_corridor", "joueurs dans l'axe entre le ballon et le but"),
                              ("demi_d", "protection_of_half_spaces", ""), ("surface_d", "protection_of_penalty_area", ""), ("z14_d", "protection_of_zone_14", "")):
                if len(z[c]) >= 10:
                    self.note(cle, e, float(np.mean(z[c])), "estimee", len(z[c]), note=("joueurs en moyenne ; " + n).strip(" ;"))
            for c, a, b in (("sup", "numerical_superiority", "numerical_inferiority"), ("dsup", "defensive_numerical_superiority", "defensive_numerical_inferiority")):
                v = np.array(z[c])
                if len(v) >= 10:
                    self.note(a, e, 100 * float((v > 0).mean()), "estimee", len(v), note="part du temps, à moins de 12 m du ballon reconstruit, sans gardien")
                    self.note(b, e, 100 * float((v < 0).mean()), "estimee", len(v), note="idem")

    # ------------------------------------------------------------ 1.2 possession et progression
    def possession(self):
        tenu = {e: sum(p["fin"] - p["debut"] for p in self.po if p["equipe"] == e) for e in EQ}
        tot = sum(tenu.values())
        for e in EQ:
            S = [s for s in self.sequences if s["equipe"] == e]
            if self.po:
                self.note("possession_percentage", e, 100 * tenu[e] / tot if tot >= 30 else None, "calculee", len(S), note=f"{tenu[e]:.1f} s sur {tot:.1f} s de ballon tenu")
                self.note("effective_possession_time", e, tenu[e], "annotee", len(S))
                self.note("possession_count", e, len(S), "annotee")
                if S:
                    self.note("average_possession_duration", e, tenu[e] / len(S), "calculee", len(S))
                    self.note("passes_per_possession", e, sum(sum(a["type"] == "passe" for a in s["actions"]) for s in S) / len(S), "calculee", len(S))
                    self.note("possession_duration", e, max(s["fin"] - s["debut"] for s in S), "annotee", len(S), note="la plus longue")
                    L = [sum(float(np.hypot(*(a["B"] - a["A"]))) for a in s["actions"] if a["A"] is not None and a["B"] is not None) for s in S if s["actions"]]
                    if L:
                        self.note("sequence_length", e, float(np.mean(L)), "calculee", len(L), note="mètres parcourus par le ballon")
                        vd = [((s["actions"][-1]["B"] if s["actions"][-1]["B"] is not None else s["actions"][-1]["A"])[0] - s["actions"][0]["A"][0]) / max(s["fin"] - s["debut"], 1) for s in S if s["actions"] and s["actions"][0]["A"] is not None and s["actions"][-1]["A"] is not None]
                        if vd:
                            self.note("direct_speed", e, float(np.mean(vd)), "calculee", len(vd), note="m/s vers le but, par possession")
                    z0 = Counter(M.zone(*s["actions"][0]["A"]) for s in S if s["actions"] and s["actions"][0]["A"] is not None)
                    z1 = Counter(M.zone(*(a["B"] if a["B"] is not None else a["A"])) for s in S if s["actions"] for a in [s["actions"][-1]] if a["A"] is not None)
                    for cle, z in (("possession_starting_zone", z0), ("possession_ending_zone", z1)):
                        if z:
                            self.note(cle, e, " ; ".join(f"{a} ({b})" for a, b in z.most_common(3)), "calculee", sum(z.values()))
                    v = [sum(a["val"] or 0 for a in s["actions"]) for s in S if s["actions"]]
                    if v:
                        self.note("xt_per_possession", e, sum(a["gain"] or 0 for s in S for a in s["actions"]) / len(S), "modele", len(S))
                        self.note("possession_value", e, float(np.mean(v)), "modele", len(v), note="valeur nette : menace gagnée moins danger des pertes, en buts")
            P = self.locp[e]
            passes = [p for p in P if p["type"] == "passe"]
            self._passes(e, P, passes, "")
            if passes:
                au_3e = lambda q: sum(a["A"] is not None and a["A"][0] >= 2 * M.X / 3 for a in self.E[q] if a["actif"])
                a, b = au_3e(e), au_3e(AUTRE[e])
                self.part("field_tilt", e, a, a + b)
                cote = Counter("gauche" if p["B"][1] < M.COULOIRS[2] else "droite" if p["B"][1] > M.COULOIRS[3] else "axe" for p in passes if p["prog"] and p["resultat"] == "reussi")
                n = sum(cote.values())
                for cle, c in (("left_side_progression", "gauche"), ("right_side_progression", "droite"), ("central_progression", "axe")):
                    self.part(cle, e, cote[c], n)
                self.part("wide_progression", e, sum(M.couloir(p["B"][1]) in (0, 4) for p in passes if p["prog"] and p["resultat"] == "reussi"), n)
                self.part("half_space_progression", e, sum(M.couloir(p["B"][1]) in (1, 3) for p in passes if p["prog"] and p["resultat"] == "reussi"), n)
                T = [f"{x['joueur']} › {y['joueur']} › {z}" for x, y in zip(self.passes[e], self.passes[e][1:]) if x["resultat"] == y["resultat"] == "reussi" and x["destinataire"] == y["joueur"] and y["t"] - (x["t_fin"] or x["t"]) < 10 for z in [y["destinataire"]] if z and z != x["joueur"]]
                c = [(a, b) for a, b in Counter(T).most_common(3) if b > 1]
                self.note("recurrent_passing_sequences", e, " ; ".join(f"{a} ({b} fois)" for a, b in c) if c else "aucune suite de trois joueurs répétée", "calculee", len(T))
                r = Counter((p["joueur"], p["destinataire"]) for p in self.passes[e] if p["resultat"] == "reussi" and p["destinataire"])
                self.note("preferred_passing_routes", e, " ; ".join(f"{a} › {b} ({k})" for (a, b), k in r.most_common(4)), "calculee", sum(r.values()))
                # troisième homme : A joue B, B remet aussitôt à C plus haut que B, dans une autre direction
                h = [(x, y) for x, y in zip(passes, passes[1:]) if x["resultat"] == y["resultat"] == "reussi" and x["destinataire"] == y["joueur"] and y["destinataire"] != x["joueur"] and y["t"] - (x["t_fin"] or x["t"]) <= 2 and x["B"][0] > x["A"][0] + 2 and y["B"][0] <= y["A"][0] + 2]
                self.note("third_man_combinations", e, len(h), "calculee", len(passes), note="géométrie seule (passe devant puis remise en 2 s au plus vers un autre) : à confirmer à l'image")

    def _passes(self, e, P, passes, joueur):
        """Mesures de passe communes à l'équipe et au joueur."""
        g = lambda k: self.note(k[0], e, k[1], k[2], k[3], joueur, k[4] if len(k) > 4 else "")
        tout = [p for p in (self.passes[e] if not joueur else [x for x in self.passes[e] if x["joueur"] == joueur])]
        juge = [p for p in tout if p["resultat"] != "non_visible"]
        g(("total_passes", len(tout), "annotee", None))
        g(("successful_passes", sum(p["resultat"] == "reussi" for p in tout), "annotee", len(juge)))
        g(("failed_passes", sum(p["resultat"] == "rate" for p in tout), "annotee", len(juge)))
        self.part("pass_completion", e, sum(p["resultat"] == "reussi" for p in juge), len(juge), joueur=joueur)
        if not passes:
            return
        n, ok = len(passes), [p for p in P if p["resultat"] == "reussi"]
        d = np.array([p["B"][0] - p["A"][0] for p in passes])
        s = self.m["regles"]["sens_passe_m"]
        for cle, k in (("forward_passes", (d > s).sum()), ("backward_passes", (d < -s).sum()), ("lateral_passes", (np.abs(d) <= s).sum())):
            g((cle, int(k), "calculee", n))
        self.part("forward_pass_ratio", e, int((d > s).sum()), n, joueur=joueur)
        g(("progressive_passes", sum(p["prog"] for p in ok), "calculee", n, "réussies"))
        av = [max(0, float(M.distance_but(*p["A"]) - M.distance_but(*p["B"]))) for p in ok]
        g(("progressive_distance", sum(av), "calculee", len(ok), "mètres gagnés vers le but par les passes réussies"))
        g(("verticality_index", float(d.sum() / max(sum(np.hypot(*(p["B"] - p["A"])) for p in passes), .1)), "calculee", n, "1 : tout droit vers le but ; 0 : aucun gain"))
        g(("switches_of_play", sum(M.renversement(p["A"], p["B"]) for p in ok), "calculee", n, "réussis, au moins la moitié de la largeur"))
        g(("deep_completions", sum(M.distance_but(*p["B"]) <= 20 and p["type"] == "passe" for p in ok), "calculee", n))
        g(("final_third_entries", sum(p["A"][0] < 2 * M.X / 3 <= p["B"][0] for p in ok), "calculee", n, "par la passe"))
        g(("box_entries", sum(M.dans_surface(*p["B"]) and not M.dans_surface(*p["A"]) for p in ok), "calculee", n, "par la passe"))
        g(("zone_14_entries", sum(M.dans_zone14(*p["B"]) and not M.dans_zone14(*p["A"]) for p in ok), "calculee", n))
        g(("half_space_entries", sum(M.couloir(p["B"][1]) in (1, 3) and p["B"][0] >= 2 * M.X / 3 for p in ok), "calculee", n, "dans le dernier tiers"))
        k = [p for p in ok if p["casse"] is not None]
        if k:
            nat = "annotee" if all("lignes" in p["Q"] for p in k) else "estimee"
            g(("line_breaking_passes", sum(p["casse"] > 0 for p in k), nat, len(k), "passes réussies avec bloc adverse visible"))
            g(("defensive_lines_bypassed", sum(p["casse"] for p in k), nat, len(k)))
            g(("opponents_bypassed", sum(max(0, p["pack"]) for p in k), nat, len(k)))
            g(("packing_rate", sum(max(0, p["pack"]) for p in k) / len(k), nat, len(k), "adversaires dépassés par passe réussie, sans gardien"))
        x = [p for p in passes if p["xp"] is not None and p["resultat"] in ("reussi", "rate")]
        if x:
            a, b = float(np.mean([p["xp"] for p in x])), sum(p["resultat"] == "reussi" for p in x) / len(x)
            sd = math.sqrt(sum(p["xp"] * (1 - p["xp"]) for p in x)) / len(x)
            src = Counter(p["xp_source"] for p in x)
            g(("xpass", 100 * a, "modele", len(x), f"modèle avec positions : {src['positions']}, simple : {src['simple']} ; appris sur des adultes professionnels"))
            g(("pass_completion_above_expected", 100 * (b - a), "modele", len(x), f"en points ; hasard seul : ± {196 * sd:.0f} points"))
            g(("xt_added", sum(p["gain"] or 0 for p in P), "modele", len(P), "passes réussies, en buts"))
            g(("vaep", sum(p["vaep"] or 0 for p in P), "modele", len(P), "version simplifiée, passes seulement, en buts"))
            g(("on_ball_value", sum(p["val"] or 0 for p in P), "modele", len(P), "valeur d'action PEP (pas l'OBV de StatsBomb) : menace gagnée, moins menace perdue et danger de la perte"))
        pr = [p for p in tout if p["Q"].get("pression") == "oui"]
        if "pression" in self.cles_q:
            g(("passes_under_pressure", len(pr), "annotee", len(tout)))
            self.part("pressured_pass_completion", e, sum(p["resultat"] == "reussi" for p in pr), len(pr), joueur=joueur)

    # ------------------------------------------------------------ 1.3 création et finition
    def creation(self):
        for e in EQ:
            T = self.tirs[e]
            self._tirs(e, T, "")
            self.note("crosses", e, sum(c["type"] == "centre" for c in self.E[e]), "annotee")
            self.note("successful_crosses", e, sum(c["type"] == "centre" and c["resultat"] == "reussi" for c in self.E[e]), "annotee")
            X = [t for t in T if t["xg"] is not None]
            if X:
                S = [s for s in self.sequences if s["equipe"] == e]
                self.note("xg_per_possession", e, sum(t["xg"] for t in X) / max(len(S), 1), "modele", len(S))
            self.cles, self.sca = getattr(self, "cles", {}), getattr(self, "sca", {})
            K, C, G = Counter(), Counter(), Counter()
            ass, chaine, constr, dec = Counter(), Counter(), Counter(), Counter()
            for t in T:
                av = [a for a in (t["seq"]["actions"] if t["seq"] else []) if a["t"] < t["t"]]
                p = next((a for a in reversed(av) if a["type"] in ("passe", "centre") and a["resultat"] == "reussi" and a["destinataire"] == t["joueur"] and t["t"] - (a["t_fin"] or a["t"]) < 10), None)
                if p:
                    K[p["joueur"]] += 1
                    ass[p["joueur"]] += t["xg"] or 0
                    dec[p["joueur"]] += t["resultat"] == "but"
                for a in av[-2:]:
                    C[a["joueur"]] += 1
                    G[a["joueur"]] += t["resultat"] == "but"
                for j in {a["joueur"] for a in av} | {t["joueur"]}:
                    chaine[j] += t["xg"] or 0
                    if j != t["joueur"] and not (p and j == p["joueur"]):
                        constr[j] += t["xg"] or 0
            self.cles[e] = dict(key_passes=K, shot_creating_actions=C, goal_creating_actions=G, assists=dec, expected_assists_xa=ass, xg_chain=chaine, xg_buildup=constr)
            if self.ev:
                self.note("key_passes", e, sum(K.values()), "calculee", len(T))
                self.note("shot_creating_actions", e, sum(C.values()), "calculee", len(T), note="les deux dernières actions avant chaque tir")
                self.note("goal_creating_actions", e, sum(G.values()), "calculee", len(T))
                self.note("assists", e, sum(dec.values()), "calculee", len(T))
                if X:
                    self.note("expected_assists_xa", e, sum(ass.values()), "modele", len(T), note="méthode « xG assisté » : xG du tir qui suit la passe")
            for cle, q in (("through_balls", "profondeur"), ("cutbacks", "retrait")):
                if q in self.cles_q:
                    self.note(cle, e, sum(a["Q"].get(q) == "oui" for a in self.E[e]), "annotee")
        a, b = ([t["xg"] for t in self.tirs[e] if t["xg"] is not None] for e in EQ)
        if a or b:
            for e, r in (("nous", M.points_attendus(a, b)), ("adverse", M.points_attendus(b, a))):
                self.note("match_xpts", e, r["xpts"], "modele", len(a) + len(b), note=f"victoire {100 * r['victoire']:.0f} %, nul {100 * r['nul']:.0f} %, défaite {100 * r['defaite']:.0f} % ; suppose des tirs indépendants")

    def _tirs(self, e, T, joueur):
        g = lambda cle, v, nat, n=None, note="": self.note(cle, e, v, nat, n, joueur, note)
        r = Counter(t["resultat"] for t in T)
        g("non_penalty_goals", sum(t["resultat"] == "but" and t["Q"].get("cpa") != "penalty" for t in T), "annotee", len(T))
        g("total_shots", len(T), "annotee")
        g("shots_on_target", r["cadre"] + r["but"], "annotee", len(T))
        g("shots_off_target", r["non_cadre"], "annotee", len(T))
        g("blocked_shots", r["contre"], "annotee", len(T))
        g("goals", r["but"], "annotee", len(T))
        if not T:
            return
        X = [t for t in T if t["xg"] is not None]
        if X:
            s, sd = sum(t["xg"] for t in X), math.sqrt(sum(t["xg"] * (1 - t["xg"]) for t in X))
            b = sum(t["resultat"] == "but" for t in X)
            g("expected_goals_xg", s, "modele", len(X), "appris sur des adultes professionnels : ordre de grandeur, pas une vérité à notre niveau")
            g("non_penalty_xg", sum(t["xg"] for t in X if not t["penalty"]), "modele", len(X))
            g("xg_per_shot", s / len(X), "modele", len(X))
            g("goals_minus_xg", b - s, "modele", len(X), f"hasard seul : ± {1.96 * sd:.1f} but")
            g("shot_distance", float(np.mean([M.distance_but(*t["A"]) for t in X])), "calculee", len(X))
            g("shot_angle", float(np.degrees(np.mean([M.angle_but(*t["A"]) for t in X]))), "calculee", len(X), "ouverture du but vue du ballon, en degrés")
            c = [t for t in X if t["resultat"] in ("cadre", "but") and "cadre_y" in t["Q"] and "cadre_z" in t["Q"]]
            if c:
                g("post_shot_xg", float(sum(M.predire("xg_cadre", M.f_cadre(*t["A"], t["Q"]["cadre_y"], t["Q"]["cadre_z"], int(t["Q"].get("corps") == "tete")))[0] for t in c)), "modele", len(c))
            z = [M.contexte_tir(*t["A"], t["adv"], None)[1] for t in X if t["adv"] is not None]
            if z:
                g("defensive_pressure_at_shot", float(np.mean(z)), "estimee", len(z), "distance du défenseur le plus proche, en mètres")
        self.part("shot_conversion_rate", e, r["but"], len(T), joueur=joueur)
        if "grosse_occasion" in self.cles_q:
            G = [t for t in T if t["Q"].get("grosse_occasion") == "oui"]
            g("big_chances", len(G), "annotee", len(T))
            g("big_chances_missed", sum(t["resultat"] != "but" for t in G), "annotee", len(G))

    # ------------------------------------------------------------ 1.4 pressing
    def pressing(self):
        self.pressions = []
        R = self.r["rayon_pression_m"]
        ouvert, arrivee, delai = {}, {}, {e: [] for e in EQ}
        dist = {e: [] for e in EQ}
        prec = None
        for i in range(len(self.t)):
            k = self.porteur[i]
            if k != prec:
                prec, debut, touche = k, self.t[i], False
            if k is None:
                actifs = {}
            else:
                e = AUTRE[k[0]]
                P = self.P[e][i]
                d = np.hypot(*(P - self.ball[i]).T)
                if np.isfinite(d).sum() >= self.r["joueurs_mini"]:
                    dist[e].append(np.nanmin(d))
                    if np.nanmin(d) <= R and not touche:
                        touche = True
                        delai[e].append(self.t[i] - debut)
                actifs = {(e, self.J[e][j], k): None for j in np.flatnonzero(d <= R)}
            for a in list(ouvert):
                if a not in actifs:
                    t0 = ouvert.pop(a)
                    if self.t[i] - t0 >= .3:
                        self.pressions.append(dict(equipe=a[0], joueur=a[1], cible=a[2], debut=t0, fin=float(self.t[i])))
            for a in actifs:
                ouvert.setdefault(a, float(self.t[i]))
        rec = {e: [s["debut"] for s in self.sequences if s["equipe"] == e] for e in EQ}
        for p in self.pressions:
            p["succes"] = any(p["debut"] <= t <= p["fin"] + 5 for t in rec[p["equipe"]])
            i = self.instant(p["debut"])
            p["lieu"] = self.oriente(p["equipe"], i, self.ball[i])
            j = self.J[p["equipe"]].index(p["joueur"])
            q = max(0, i - int(1 / self.dt))
            v = np.hypot(*self.V[p["equipe"]][q:i + 1, j].T) if self.dt else np.zeros(0)
            p["vitesse"] = float(np.nanmean(v)) * 3.6 if np.isfinite(v).any() else None
        for e in EQ:
            tenu = sum(k is not None and k[0] == AUTRE[e] for k in self.porteur) * self.dt
            if tenu < self.m["regles"]["duree_min_s"]:
                continue
            Z = [p for p in self.pressions if p["equipe"] == e]
            nt = f"adversaire à moins de {R:g} m du porteur pendant 0,3 s ; {tenu:.0f} s de porteur adverse suivi"
            self.note("pressures", e, len(Z), "estimee", len(Z), note=nt)
            self.note("pressing_frequency", e, len(Z) / tenu * 60, "estimee", len(Z), note="par minute de porteur adverse suivi")
            self.note("distance_to_ball_carrier", e, float(np.mean(dist[e])), "estimee", len(dist[e]), note="plus proche joueur, en mètres")
            self.note("pressure_on_ball_carrier", e, 100 * float((np.array(dist[e]) <= R).mean()), "estimee", len(dist[e]), note="part du temps de port sous pression")
            if delai[e]:
                self.note("time_to_pressure", e, float(np.mean(delai[e])), "estimee", len(delai[e]), note="depuis la réception, réceptions pressées seulement")
            if Z:
                self.part("pressing_success_rate", e, sum(p["succes"] for p in Z), len(Z), "estimee", note="récupération dans les 5 s")
                self.note("successful_pressures", e, sum(p["succes"] for p in Z), "estimee", len(Z))
                self.note("pressing_height", e, float(np.mean([p["lieu"][0] for p in Z])), "estimee", len(Z), note="distance à son but")
                self.note("pressing_duration", e, float(np.mean([p["fin"] - p["debut"] for p in Z])), "estimee", len(Z))
                col = sum(any(q is not p and q["cible"] == p["cible"] and q["debut"] < p["fin"] and p["debut"] < q["fin"] for q in Z) for p in Z)
                self.note("collective_pressures", e, col, "estimee", len(Z), note="pressions où un partenaire presse le même porteur au même moment")
                v = [p["vitesse"] for p in Z if p["vitesse"] is not None]
                if v:
                    self.note("pressing_speed", e, float(np.mean(v)), "estimee", len(v), note="km/h, dans la seconde avant")
        for e in EQ:
            o = AUTRE[e]
            P = [p for p in self.passes[o] if p["A"] is not None and p["A"][0] < .6 * M.X]
            D = [a for a in self.E[e] if a["type"] in ("tacle", "interception", "faute") and a["A"] is not None and a["A"][0] > .4 * M.X]
            D += [a for a in self.ev if a["type"] == "duel" and a["A"] is not None and next((s["equipe"] for s in self.sequences if s["debut"] <= a["t"] <= s["fin"]), None) == o and (a["A"][0] > .4 * M.X if a["equipe"] == e else a["A"][0] < .6 * M.X)]
            if P and D:
                v = len(P) / len(D)
                self.note("ppda", e, v, "calculee", len(D), note=f"{len(P)} passes adverses pour {len(D)} actions défensives (tacles, interceptions, fautes, duels) dans la zone des 60 % ; plus bas = pressing plus actif")
                self.note("oppda", o, v, "calculee", len(D), note="PPDA de l'adversaire")
            H = [s for s in self.sequences if s["equipe"] == e and s["i"] and s["actions"] and s["actions"][0]["A"] is not None]
            if H:
                self.note("high_turnovers", e, sum(M.distance_but(*s["actions"][0]["A"]) <= 40 for s in H), "calculee", len(H), note="possessions gagnées à 40 m du but adverse au plus")
            R_ = [a["A"][0] for a in self.E[e] if a["type"] == "recuperation" and a["A"] is not None]
            if self.ev:
                self.note("recoveries", e, sum(a["type"] == "recuperation" for a in self.E[e]), "annotee")
                self.note("recovery_height", e, float(np.mean(R_)) if R_ else None, "calculee", len(R_))
            types = {a["type"] for a in self.ev}
            for t, cle in (("interception", "interceptions"), ("tacle", "tackles"), ("degagement", "clearances"), ("faute", "fouls_committed")):
                if t in types:
                    self.note(cle, e, sum(a["type"] == t for a in self.E[e]), "annotee")
            for src, cle in (("total_shots", "shots_conceded"), ("shots_on_target", "shots_on_target_conceded"), ("big_chances", "big_chances_conceded"), ("box_entries", "box_entries_allowed"), ("final_third_entries", "final_third_entries_allowed"), ("progressive_passes", "progressive_passes_allowed"),
                             ("expected_goals_xg", "expected_goals_against_xga"), ("xt_added", "expected_threat_against_xta"), ("line_breaking_passes", "defensive_line_breaks_allowed")):
                x = next((q for q in self.out if q["cle"] == src and q["equipe"] == o and not q["joueur"]), None)
                if x:
                    self.note(cle, e, x["valeur"], x["nature"], x["n"], note=x["note"])

    # ------------------------------------------------------------ 1.5 transitions
    def transitions(self):
        fin = max([s["fin"] for s in self.sequences], default=0)
        self.pertes = {e: [] for e in EQ}
        T = [s for s in self.sequences if s["equipe"] != "aucune"]
        for a, b in zip(T, T[1:]):
            if a["equipe"] != b["equipe"] and st.periode(self.m, a["fin"]) is st.periode(self.m, b["debut"]):
                r = next((s["debut"] for s in T if s["equipe"] == a["equipe"] and s["debut"] > b["debut"]), None)
                self.pertes[a["equipe"]].append(dict(t=a["fin"], prise=b["debut"], reprise=r, seq=b, suivi=fin - a["fin"]))
        for e in EQ:
            L = self.pertes[e]
            if not L:
                continue
            for w in self.r["fenetres_recuperation_s"]:
                c = [p for p in L if p["suivi"] >= w or (p["reprise"] and p["reprise"] - p["t"] <= w)]
                if w in (3, 5, 8, 10):
                    self.part(f"{w}_second_recovery_rate", e, sum(bool(p["reprise"]) and p["reprise"] - p["t"] <= w for p in c), len(c))
            v = [p["reprise"] - p["t"] for p in L if p["reprise"]]
            if v:
                self.note("time_to_recover", e, float(np.median(v)), "calculee", len(v), note="médiane ; les ballons jamais repris ne comptent pas")
            z = defaultdict(list)
            for p in L:
                i = self.instant(p["t"])
                if i is None or not np.isfinite(self.ball[max(0, i - 3):i + 4, 0]).any():
                    continue
                k = max(0, i - 3) + int(np.flatnonzero(np.isfinite(self.ball[max(0, i - 3):i + 4, 0]))[0])
                b = self.oriente(e, k, self.ball[k])
                P, _, _ = self.cadre(e, k)
                Q, _, _ = self.cadre(AUTRE[e], k, e)
                if min(len(P), len(Q)) < self.r["joueurs_mini"]:
                    continue
                z["autour"].append((np.hypot(*(P - b).T) <= 10).sum())
                z["bilan"].append((np.hypot(*(P - b).T) <= 15).sum() - (np.hypot(*(Q - b).T) <= 15).sum())
                z["equilibre"].append((P[:, 0] < b[0]).sum() - (Q[:, 0] < b[0]).sum())
                z["dist"].append(np.sort(np.hypot(*(P - b).T))[:4].mean())
                z["danger"].append(M.danger_perte(*b))
            for c, cle, n in (("autour", "players_around_ball_loss", "à moins de 10 m"), ("bilan", "numerical_balance_at_loss", "nous moins eux, à moins de 15 m"), ("equilibre", "rest_defence_at_loss", "nos joueurs moins les leurs derrière le ballon"), ("dist", "distance_between_players_at_ball_loss", "moyenne des quatre plus proches du ballon")):
                if z[c]:
                    self.note(cle, e, float(np.mean(z[c])), "estimee", len(z[c]), note=n)
            if z["danger"]:
                self.note("transition_vulnerability", e, float(np.mean(z["danger"])), "modele", len(z["danger"]), note="buts attendus adverses dans les 15 s selon le lieu de la perte, moyenne des professionnels")
            cp = [p for p in L if any(q["equipe"] == e and p["prise"] <= q["debut"] <= p["prise"] + self.r["fenetre_transition_s"] for q in self.pressions)]
            if self.pressions:
                self.note("counterpressing_count", e, len(cp), "estimee", len(L), note=f"pertes suivies d'une pression en {self.r['fenetre_transition_s']:g} s")
            # l'autre équipe vient de récupérer
            o, F = AUTRE[e], self.r["fenetre_contre_attaque_s"]
            G = []
            for p in L:
                A = [a for a in p["seq"]["actions"] if a["t"] <= p["prise"] + F]
                G.append((p, A))
            premier = [A[0] for _, A in G if A and A[0]["type"] == "passe"]
            if premier:
                self.part("first_pass_success", o, sum(a["resultat"] == "reussi" for a in premier), len(premier))
                d = [a for a in premier if a["A"] is not None and a["B"] is not None]
                self.note("first_pass_direction", o, " ; ".join(f"{k} ({n})" for k, n in Counter("avant" if a["B"][0] - a["A"][0] > 2 else "arrière" if a["B"][0] - a["A"][0] < -2 else "latérale" for a in d).most_common()) or None, "calculee", len(d))
            ca = [(p, A) for p, A in G if A and A[0]["A"] is not None and max(((a["B"] if a["B"] is not None and a["resultat"] == "reussi" else a["A"])[0] for a in A if a["A"] is not None), default=0) >= max(2 * M.X / 3, A[0]["A"][0] + 20)]
            self.note("counterattack_count", o, len(ca), "calculee", len(L), note=f"dernier tiers atteint et 20 m gagnés en {F:g} s après la récupération")
            self.note("counterattacks_conceded", e, len(ca), "calculee", len(L))
            sh = [a for _, A in G for a in A if a["type"] == "tir"]
            self.note("shots_after_recovery", o, len(sh), "calculee", len(L), note=f"dans les {F:g} s")
            self.note("shots_conceded_after_loss", e, len(sh), "calculee", len(L))
            self.note("goals_after_recovery", o, sum(a["resultat"] == "but" for a in sh), "calculee", len(L))
            self.note("goals_conceded_after_loss", e, sum(a["resultat"] == "but" for a in sh), "calculee", len(L))
            self.note("transition_xt", o, float(sum(a["gain"] or 0 for _, A in G for a in A)), "modele", len(L))
            self.note("transition_xta", e, float(sum(a["gain"] or 0 for _, A in G for a in A)), "modele", len(L))
            if sh:
                self.note("transition_xg", o, float(sum(a["xg"] or 0 for a in sh)), "modele", len(sh))
                self.note("transition_xga", e, float(sum(a["xg"] or 0 for a in sh)), "modele", len(sh))

    # ------------------------------------------------------------ 1.6 réseau
    def reseau(self):
        self.R = {}
        for e in EQ:
            P = [p for p in self.passes[e] if p["resultat"] == "reussi" and p["destinataire"]]
            N = sorted({p["joueur"] for p in P} | {p["destinataire"] for p in P}, key=lambda j: (not j.isdigit(), int(j) if j.isdigit() else 0, j))
            if len(N) < 5 or len(P) < 10:
                continue
            W, X = np.zeros((len(N), len(N))), np.zeros((len(N), len(N)))
            for p in P:
                a, b = N.index(p["joueur"]), N.index(p["destinataire"])
                W[a, b] += 1
                X[a, b] += p["gain"] or 0
            r = M.reseau(W)
            self.R[e] = dict(noms=N, W=W, X=X, r=r)
            n = len(P)
            jo = lambda v: " ; ".join(f"{N[i]} ({v[i]:.2f})" for i in np.argsort(-v)[:3])
            for c, cle, nt in (("densite", "pass_network_density", "relations utilisées sur relations possibles"), ("reciprocite", "pass_reciprocity", "part des relations qui vont dans les deux sens"), ("triangles_equipe", "passing_triangles", "groupes de trois joueurs tous reliés"),
                               ("regroupement_moyen", "clustering_coefficient", ""), ("modularite", "network_modularity", "au-dessus de 0,3 : sous-groupes marqués"), ("connexite", "network_connectivity", "part des paires reliées par un chemin de passes"),
                               ("dependance", "network_dependency", f"part du joueur le plus sollicité ; équilibre parfait : {1 / len(N):.2f}"), ("concentration", "passing_concentration_index", f"équilibre parfait : {1 / len(N):.2f}"), ("previsibilite", "passing_predictability", "0 : toutes les relations équiprobables ; 1 : une seule")):
                self.note(cle, e, float(r[c]), "calculee", n, note=nt)
            self.note("network_xt", e, float(X.sum()), "modele", n)
            U = [(W[i, j] + W[j, i], N[i], N[j]) for i in range(len(N)) for j in range(i)]
            self.note("preferred_passing_partners", e, " ; ".join(f"{a}–{b} ({int(k)})" for k, a, b in sorted(U, reverse=True)[:4]), "calculee", n)
            Z = sorted(((X[i, j], N[i], N[j]) for i in range(len(N)) for j in range(len(N)) if W[i, j]), reverse=True)[:3]
            self.note("high_value_passing_relationships", e, " ; ".join(f"{a} › {b} ({k:+.3f})" for k, a, b in Z), "modele", n)
            pg = Counter((p["joueur"], p["destinataire"]) for p in P if p.get("prog"))
            self.note("progressive_passing_relationships", e, " ; ".join(f"{a} › {b} ({k})" for (a, b), k in pg.most_common(3)) or "aucune", "calculee", sum(pg.values()))
            for c, cle in (("degre", "degree_centrality"), ("degre_entrant", "in_degree_centrality"), ("degre_sortant", "out_degree_centrality"), ("degre_pondere", "weighted_degree_centrality"), ("intermediarite", "betweenness_centrality"), ("proximite", "closeness_centrality"),
                           ("vecteur_propre", "eigenvector_centrality"), ("pagerank", "pagerank"), ("regroupement", "network_clustering")):
                self.note(cle, e, jo(np.asarray(r[c], float)), "calculee", n, note="trois premiers joueurs")
                for i, j in enumerate(N):
                    self.note(cle, e, float(r[c][i]), "calculee", n, joueur=j)
            for i, j in enumerate(N):
                self.note("player_isolation_index", e, float(1 - r["part"][i] * len(N)) if r["part"][i] * len(N) < 1 else 0., "calculee", n, joueur=j, note="0 : autant ou plus de passes que la moyenne ; 1 : aucune")

    # ------------------------------------------------------------ 1.7 physique
    def physique(self):
        self.F = {}
        r = self.r
        for (e, j), S in self.seg.items():
            if (e, j) in self.m["physique_exclus"] or not S:
                continue
            self.F[e, j] = M.physique(S, r["zones_vitesse_kmh"], r["acceleration_ms2"], r["deceleration_ms2"], sprint=self.m["regles"]["sprint_kmh"], sprint_s=self.m["regles"]["sprint_s"], intense=r["zones_vitesse_kmh"][2])
        nt = "estimation par la vidéo, à ne pas comparer à un GPS"
        def ecrire(e, L, joueur=""):
            D, T = sum(f["distance"] for f in L), sum(f["duree"] for f in L)
            if T < self.m["regles"]["duree_min_s"]:
                return
            v = np.concatenate([f["vitesses"] for f in L])
            z = sum(f["zones"] for f in L)
            g = lambda cle, x, n=None, note=nt: self.note(cle, e, x, "estimee", n, joueur, note)
            tout = joueur or len(L) == len(self.J[e])
            nn = nt if tout else f"{len(L)} joueurs mesurés sur {len(self.J[e])} ; {nt}"
            g("total_distance", D, len(L), nn)
            g("distance_per_minute", D / T * 60, len(L), nn + " ; par joueur suivi")
            g("average_speed", float(v.mean()), len(L), nn)
            g("median_speed", float(np.median(v)), len(L), nn)
            g("maximum_speed", max(f["vmax"] for f in L), len(L), "tenue 1 s ; " + nn)
            for k in range(5):
                g(f"zone_{k + 1}", float(z[k]), len(L), nn)
            g("high_speed_running_distance", float(z[3:].sum()), len(L), nn)
            g("high_speed_running_count", sum(len(f["courses_hi"]) for f in L), len(L), nn)
            g("sprint_count", sum(len(f["sprints"]) for f in L), len(L), nn)
            g("sprint_distance", float(sum(s["distance"] for f in L for s in f["sprints"])), len(L), nn)
            for w in (1, 3, 5, 10):
                p = [M.pointe(f["cumul"], w * 60) for f in L]
                if any(p):
                    g(f"peak_{w}_minute_demands", max(x for x in p if x), sum(x is not None for x in p), "m/min, joueur le plus haut ; " + nt)
        for e in EQ:
            L = [f for k, f in self.F.items() if k[0] == e]
            if L:
                ecrire(e, L)
                for phase, cle in ((e, "in_possession_distance"), (AUTRE[e], "out_of_possession_distance")):
                    d = 0.
                    for f in L:
                        for t, q in f["cumul"]:
                            i = np.clip(np.searchsorted(self.t, t), 0, len(self.t) - 1)
                            d += float(q[self.poss[i] == phase].sum())
                    self.note(cle, e, d, "estimee", len(L), note=nt)
            for k, f in self.F.items():
                if k[0] == e:
                    ecrire(e, [f], k[1])

    # ------------------------------------------------------------ 1.8 temps
    def temps(self):
        couv = self.m.get("evenements_couverts") or []
        if not couv:
            return
        a, b = couv[0][0], couv[-1][1]
        self.fenetre = next((w for w in sorted(self.r["fenetres_minutes"], reverse=True) if (b - a) / 60 >= 4 * w), None)
        w = (self.fenetre or 0) * 60
        dans = lambda t, u: u - w < t <= u
        if w:
            u = np.arange(a + w, b + 1e-6, max(w / 6, 10))
            for e in EQ:
                acts = [x for x in self.E[e] if x["actif"]]
                f = {"rolling_xt": [sum(x["gain"] or 0 for x in acts if dans(x["t"], q)) for q in u],
                     "rolling_xg": [sum(x["xg"] or 0 for x in acts if dans(x["t"], q)) for q in u]}
                rec = lambda q, eq: sum(max(0, min(p["fin"], q) - max(p["debut"], q - w)) for p in self.po if p["equipe"] == eq)
                f["rolling_possession"] = [100 * rec(q, e) / max(rec(q, e) + rec(q, AUTRE[e]), .1) for q in u]
                for cle, v in f.items():
                    self.series[cle][e] = [(round(float(q), 1), round(float(x), 4)) for q, x in zip(u, v)]
                    self.note(cle, e, max(v), "modele" if "x" in cle[-2:] else "calculee", len(u), note=f"maximum sur une fenêtre glissante de {self.fenetre} min")
            d = [x[1] - y[1] for x, y in zip(self.series["rolling_xt"]["nous"], self.series["rolling_xt"]["adverse"])]
            for e, s in (("nous", 1), ("adverse", -1)):
                self.series["momentum"][e] = [(round(float(q), 1), round(s * x, 4)) for q, x in zip(u, d)]
                self.note("momentum_index", e, float(np.mean(d)) * s, "modele", len(u), note=f"xT gagné moins xT concédé, moyenne des fenêtres de {self.fenetre} min")
                self.note("dominance_duration", e, 100 * float((s * np.array(d) > 0).mean()), "modele", len(u), note="part du temps où notre xT glissant dépasse celui de l'autre")
        # score
        init = next((x["detail"] for x in self.moments if x["type"] == "score_initial"), None)
        if init or any(t["resultat"] == "but" for e in EQ for t in self.tirs[e]):
            try:
                s = [int(x) for x in (init or "0-0").split("-")]
            except ValueError:
                raise st.Erreur("moments.csv : score_initial s'écrit 1-0")
            B = sorted([(t["t"], 0 if e == "nous" else 1) for e in EQ for t in self.tirs[e] if t["resultat"] == "but"])
            bornes, etats = [a] + [t for t, _ in B] + [b], []
            for (t0, t1), g in zip(zip(bornes, bornes[1:]), [None] + [g for _, g in B]):
                if g is not None:
                    s[g] += 1
                etats.append((t0, t1, "mène" if s[0] > s[1] else "mené" if s[0] < s[1] else "égalité"))
            self.etats = etats
            for e in EQ:
                inv = {"mène": "mené", "mené": "mène", "égalité": "égalité"}
                o = []
                for n in ("mène", "égalité", "mené"):
                    Z = [(x, y) for x, y, z in etats if (z if e == "nous" else inv[z]) == n]
                    d = sum(y - x for x, y in Z)
                    if d:
                        o.append(f"{n} {d / 60:.0f} min : xT {sum(x['gain'] or 0 for x in self.E[e] for p, q in Z if p <= x['t'] < q):.2f}")
                self.note("game_state_analysis", e, " ; ".join(o), "modele", len(etats))

    # ------------------------------------------------------------ 1.9 coups de pied arrêtés
    def cpa(self):
        if "cpa" not in self.cles_q:
            return
        for e in EQ:
            C = [a for a in self.E[e] if a["Q"].get("cpa") and a["Q"]["cpa"] != "engagement"]
            T = [t for t in self.tirs[e] if t["Q"].get("cpa") or any(0 < t["t"] - c["t"] <= 15 and c["seq"] is t["seq"] for c in C)]
            self.note("set_piece_count", e, len(C), "annotee", note=" ; ".join(f"{k} {n}" for k, n in Counter(a["Q"]["cpa"] for a in C).most_common()))
            for cle, v in (("shots_per_set_piece", len(T)), ("goals_per_set_piece", sum(t["resultat"] == "but" for t in T))):
                if C:
                    self.note(cle, e, v / len(C), "calculee", len(C))
            self.note("set_piece_xg", e, float(sum(t["xg"] or 0 for t in T)), "modele", len(T), note="tirs dans les 15 s, même possession")
            self.note("set_piece_xga", AUTRE[e], float(sum(t["xg"] or 0 for t in T)), "modele", len(T))
            for q, cle in (("premier_contact", "first_contact_rate"), ("second_ballon", "second_ball_recovery")):
                v = [a["Q"][q] for a in C if q in a["Q"]]
                self.part(cle, e, v.count(e), len(v), "annotee")

    # ------------------------------------------------------------ 2. joueurs
    def joueurs(self):
        self.liste = []
        cles = sorted(set(self.pos) | {(x["equipe"], x["joueur"]) for x in self.ev if x["joueur"]}, key=lambda k: (EQ.index(k[0]), not k[1].isdigit(), int(k[1]) if k[1].isdigit() else 0, k[1]))
        for e, j in cles:
            role = self.m.get("roles", {}).get(f"{e}:{j}", "")
            if not j.isdigit() and not role:
                continue
            self.liste.append((e, j, role))
            mine = [x for x in self.E[e] if x["joueur"] == j]
            P = [p for p in self.locp[e] if p["joueur"] == j]
            if self.ev:
                rec = [p for p in self.passes[e] if p["destinataire"] == j and p["resultat"] == "reussi"]
                self._passes(e, P, [p for p in P if p["type"] == "passe"], j)
                self._tirs(e, [t for t in self.tirs[e] if t["joueur"] == j], j)
                self.note("touches", e, len(mine) + len([p for p in rec if not any(0 <= a["t"] - (p["t_fin"] or p["t"]) < 1.5 for a in mine)]), "calculee", len(mine), j, "actions codées et réceptions sans action aussitôt")
                L = [p for p in rec if p["B"] is not None]
                if L:
                    self.note("offers_received", e, len(rec), "annotee", len(rec), j, "passes reçues")
                    self.note("xt_received", e, float(sum(M.xt(*p["B"]) for p in L)), "modele", len(L), j, "menace des zones de réception")
                    self.note("zone_14_receptions", e, sum(M.dans_zone14(*p["B"]) for p in L), "calculee", len(L), j)
                    self.note("half_space_receptions", e, sum(M.couloir(p["B"][1]) in (1, 3) for p in L), "calculee", len(L), j)
                    self.note("box_touches", e, sum(M.dans_surface(*x["A"]) for x in mine if x["A"] is not None), "calculee", len(mine), j)
                    e_l = [(p, M.lignes(p["adv"][:, 0])) for p in L if p["adv"] is not None]
                    e_l = [(p, g) for p, g in e_l if g]
                    if e_l:
                        self.note("between_lines_receptions", e, sum(g["hauteurs"][0] < p["B"][0] < g["hauteurs"][-1] for p, g in e_l), "estimee", len(e_l), j, "entre la première et la dernière ligne adverse")
                    tb = []
                    for p in rec:
                        n = next((a for a in mine if a["t"] >= (p["t_fin"] or p["t"]) - .05), None)
                        if n and n["t"] - (p["t_fin"] or p["t"]) < 15:
                            tb.append(n["t"] - (p["t_fin"] or p["t"]))
                    if tb:
                        self.note("time_on_ball", e, float(np.mean(tb)), "calculee", len(tb), j, "secondes entre réception et action suivante")
                        self.note("decision_time", e, float(np.median(tb)), "calculee", len(tb), j, "médiane ; mesure la durée du geste entier, pas la réflexion")
                for cle, c in self.cles[e].items():
                    if self.tirs[e]:
                        self.note(cle, e, c[j], "modele" if "x" in cle[:2] or "expected" in cle else "calculee", len(self.tirs[e]), j)
                D = [d for d in self.ev if d["type"] == "duel" and ((d["equipe"], d["joueur"]) == (e, j) or (d["equipe"] != e and d["adversaire"] == j))]
                if D:
                    g = [("gagne" if d["equipe"] == e else "perdu") == d["resultat"] for d in D if d["resultat"] != "non_visible"]
                    tenu = lambda d: next((s["equipe"] for s in self.sequences if s["debut"] <= d["t"] <= s["fin"]), None)
                    for cote, a, b in ((e, "offensive_duels", "offensive_duel_success"), (AUTRE[e], "defensive_duels", "defensive_duel_success")):
                        Z = [d for d in D if tenu(d) == cote]
                        self.note(a, e, len(Z), "annotee", len(D), j)
                        self.part(b, e, sum(("gagne" if d["equipe"] == e else "perdu") == d["resultat"] for d in Z), sum(d["resultat"] != "non_visible" for d in Z), "annotee", j)
                self.note("ball_recoveries", e, sum(x["type"] == "recuperation" for x in mine), "annotee", None, j)
                self.note("turnovers", e, sum(x["type"] == "perte" or (x["type"] in ("passe", "centre", "conduite", "dribble") and x["resultat"] == "rate") for x in mine) - sum(x["type"] == "perte" and any(y["resultat"] == "rate" and abs((y["t_fin"] or y["t"]) - x["t"]) < .5 for y in mine) for x in mine), "annotee", len(mine), j)
                pd = [p for p in P if p["resultat"] == "rate"]
                if pd:
                    self.note("dangerous_turnovers", e, float(sum(M.danger_perte(*p["B"]) for p in pd)), "modele", len(pd), j, "buts attendus adverses après ces pertes, selon le lieu")
            if (e, j) in self.pos:
                self._joueur_espace(e, j)
            Z = [p for p in self.pressions if (p["equipe"], p["joueur"]) == (e, j)]
            if any(k and k[0] == AUTRE[e] for k in self.porteur) and (e, j) in self.pos:
                self.note("pressures", e, len(Z), "estimee", len(Z), j)
                self.note("successful_pressures", e, sum(p["succes"] for p in Z), "estimee", len(Z), j, "récupération collective dans les 5 s")

    def _joueur_espace(self, e, j):
        k = self.J[e].index(j)
        P = self.P[e][:, k]
        ok = np.flatnonzero(np.isfinite(P[:, 0]))
        Q = np.array([self.oriente(e, i, P[i]) for i in ok])
        c = np.array([M.couloir(y) for y in Q[:, 1]])
        self.note("zone_occupation", e, " / ".join(f"{100 * (c == q).mean():.0f}" for q in range(5)), "estimee", len(ok), j, "% du temps : aile gauche / demi-espace gauche / axe / demi-espace droit / aile droite")
        if self.ind[e][j] and len(self.ind[e][j]) >= 5:
            a = np.array(self.ind[e][j])
            self.note("individual_pitch_control", e, 100 * float(a[:, 0].mean()), "modele", len(a), j, "part du terrain")
            self.note("pitch_control_contribution", e, 100 * float(a[:, 1].mean()), "modele", len(a), j, "part de l'espace pondéré par la menace")
            self.note("voronoi_area", e, float(np.mean(self.vor[e][j])), "estimee", len(self.vor[e][j]), j)
        phase = np.where(self.poss == e, "avec", np.where(self.poss == AUTRE[e], "sans", ""))
        ref = M.fantome(self.P[e], k, phase)
        self.ref = getattr(self, "ref", {})
        self.ref[e, j] = ref
        d = np.hypot(*(P - ref).T)
        if np.isfinite(d).sum() * self.dt >= 20:
            self.note("position_deviation", e, float(np.nanmean(d)), "estimee", np.isfinite(d).sum(), j, "mètres entre sa place et sa place habituelle dans l'équipe, même phase ; ni bon ni mauvais en soi")
        # entre les lignes, marquage, équilibre
        z = defaultdict(list)
        for i in self.ech(.5):
            if not np.isfinite(P[i, 0]):
                continue
            p = self.oriente(e, i, P[i])
            B, _, _ = self.cadre(AUTRE[e], i, e)
            A, _, na = self.cadre(e, i)
            if len(B) < self.r["joueurs_mini"]:
                continue
            if self.poss[i] == e:
                g = M.lignes(B[:, 0])
                if g:
                    z["entre"].append(g["hauteurs"][0] + 1 < p[0] < g["hauteurs"][-1] - 1)
                z["libre"].append(np.hypot(*(B - p).T).min())
                z["largeur"].append(p[1] in (A[:, 1].min(), A[:, 1].max()))
                z["profond"].append(p[0] == A[:, 0].max())
                if np.isfinite(self.ball[i, 0]):
                    b = self.oriente(e, i, self.ball[i])
                    if b[0] > M.X / 2:
                        z["prev"].append(p[0] < b[0] - 1)
                    if self.porteur[i] != (e, j) and np.hypot(*(p - b)) > 3:
                        q = float(M.predire("xpasse_positions", M.f_passe_pos(b, p, B))[0])
                        z["dispo"].append(q >= self.r["option_probabilite"] and np.hypot(*(p - b)) <= 35)
                        z["soutien"].append(np.hypot(*(p - b)))
            elif self.poss[i] == AUTRE[e]:
                z["marque"].append(np.hypot(*(B - p).T).min())
                if np.isfinite(self.ball[i, 0]):
                    b = self.oriente(e, i, self.ball[i])
                    z["cote_but"].append(p[0] < b[0])
        n = lambda c: len(z[c])
        for c, cle, pct, nat, nt in (("entre", "between_lines_availability", 1, "estimee", "part du temps placé entre la première et la dernière ligne adverse, ballon à nous"), ("libre", "receiving_space_quality", 0, "estimee", "distance de l'adversaire le plus proche, ballon à nous"),
                                     ("largeur", "width_contribution", 1, "estimee", "part du temps comme joueur le plus écarté d'un côté"), ("profond", "depth_contribution", 1, "estimee", "part du temps comme joueur le plus haut"), ("prev", "rest_defence_contribution", 1, "estimee", "part du temps derrière le ballon, ballon dans le camp adverse"),
                                     ("dispo", "time_spent_available", 1, "modele", f"solution à {100 * self.r['option_probabilite']:.0f} % de réussite ou plus, à 35 m au plus ; mesure une position, pas une demande de ballon"), ("soutien", "support_distance", 0, "estimee", "mètres entre lui et le ballon"),
                                     ("marque", "marking_distance", 0, "estimee", "adversaire le plus proche, ballon à l'adversaire"), ("cote_but", "defensive_balance", 1, "estimee", "part du temps entre le ballon et notre but, ballon à l'adversaire")):
            if n(c) >= 10:
                self.note(cle, e, (100 if pct else 1) * float(np.mean(z[c])), nat, n(c), j, nt)
        self._courses(e, j, k)

    def _courses(self, e, j, k):
        """Courses sans ballon : au moins 14,4 km/h pendant 1 s, équipe en possession. Décrit un trajet, pas une intention."""
        if (e, j) in self.m["physique_exclus"]:
            return
        self.courses = getattr(self, "courses", [])
        v = np.hypot(*self.V[e][:, k].T) * 3.6
        m = np.nan_to_num(v) >= self.r["course_kmh"]
        b = np.flatnonzero(np.diff(np.concatenate([[0], m.astype(int), [0]])))
        N = Counter()
        tot = 0
        for i0, i1 in zip(b[::2], b[1::2] - 1):
            if self.t[i1] - self.t[i0] < 1 or self.poss[i0] != e or any(self.porteur[i] == (e, j) for i in range(i0, i1 + 1)) or (np.diff(self.t[i0:i1 + 1]) > .3).any():
                continue
            p, q = self.oriente(e, i0, self.P[e][i0, k]), self.oriente(e, i1, self.P[e][i1, k])
            d = q - p
            ang = abs(math.degrees(math.atan2(abs(d[1]), d[0])))
            tot += 1
            T = ["vertical_runs" if ang < 30 else "diagonal_runs" if ang < 65 else "horizontal_runs" if ang < 115 else "checking_runs"]
            B, _, _ = self.cadre(AUTRE[e], i1, e)
            if len(B) >= self.r["joueurs_mini"] and q[0] > B[:, 0].max() > p[0]:
                T.append("runs_in_behind")
            if M.dans_surface(*q) and not M.dans_surface(*p):
                T.append("box_runs")
            if M.couloir(q[1]) in (1, 3) and M.couloir(p[1]) not in (1, 3):
                T.append("half_space_runs")
            if np.isfinite(self.ball[i0, 0]) and np.isfinite(self.ball[i1, 0]):
                a, c = self.oriente(e, i0, self.ball[i0]), self.oriente(e, i1, self.ball[i1])
                if p[0] < a[0] - 1 and q[0] > c[0] + 1:
                    ext = abs(q[1] - M.Y / 2) > abs(c[1] - M.Y / 2)
                    if np.hypot(*(p - a)) < 25:
                        T.append("overlapping_runs" if ext else "underlapping_runs")
                if np.hypot(*(q - c)) < np.hypot(*(p - a)) - 5:
                    T.append("support_runs")
            recu = any(x["destinataire"] == j and self.t[i0] <= x["t"] <= self.t[i1] + 2 for x in self.passes[e])
            N.update(T)
            self.courses.append(dict(equipe=e, joueur=j, debut=round(float(self.t[i0]), 1), fin=round(float(self.t[i1]), 1), depart=p.round(1).tolist(), arrivee=q.round(1).tolist(), types=T, recu=recu))
        if (self.poss == e).sum() * self.dt >= 20:
            for cle in ("vertical_runs", "diagonal_runs", "horizontal_runs", "checking_runs", "runs_in_behind", "box_runs", "half_space_runs", "overlapping_runs", "underlapping_runs", "support_runs"):
                self.note(cle, e, N[cle], "estimee", tot, j, "courses à 14,4 km/h ou plus pendant 1 s, sans ballon")

    # ------------------------------------------------------------ 2.3 et 2.4 : sans ballon et décision
    def sans_ballon(self, pas=2.):
        """Contrefactuel : que vaudrait l'espace contrôlé si le joueur était resté sur place pendant 2 s ?"""
        G = M.mailles(24, 15)
        n = int(round(pas / self.dt)) if self.dt else 0
        S = defaultdict(list)
        for i in range(0, len(self.t) - n, n or 1):
            e = self.poss[i]
            if not n or e not in EQ or self.poss[i + n] != e or self.t[i + n] - self.t[i] > pas + .3:
                continue
            o = AUTRE[e]
            A, VA, na = self.cadre(e, i + n)
            B, VB, _ = self.cadre(o, i + n, e)
            if min(len(A), len(B)) < self.r["joueurs_mini"]:
                continue
            bal = self.oriente(e, i + n, self.ball[i + n]) if np.isfinite(self.ball[i + n, 0]) else None
            c, ci, _ = M.controle(A, VA, B, VB, bal, G)
            v = M.valeur_espace(c, G)
            for a, nom in enumerate(na):
                k = self.J[e].index(nom)
                if not np.isfinite(self.P[e][i, k, 0]) or (e, nom) in self.m["physique_exclus"] or self.porteur[i + n] == (e, nom):
                    continue
                p0 = self.oriente(e, i, self.P[e][i, k])
                if np.hypot(*(p0 - A[a])) < 3:
                    S[e, nom].append((0., 0.))
                    continue
                A2, V2 = A.copy(), VA.copy()
                A2[a], V2[a] = p0, 0
                c2, ci2, _ = M.controle(A2, V2, B, VB, bal, G)
                autres = np.delete(np.arange(len(A)), a)
                S[e, nom].append((v - M.valeur_espace(c2, G), M.valeur_espace(ci[:, autres].sum(1), G) - M.valeur_espace(ci2[:, autres].sum(1), G)))
        nt = "variation du contrôle pondéré par la menace, en points, par déplacement de 2 s ; adversaires supposés inchangés sans lui : hypothèse forte"
        for (e, j), v in S.items():
            if len(v) >= 10 and any(q[:2] == (e, j) for q in self.liste):
                v = 100 * np.array(v)
                self.note("off_ball_value", e, float(v[:, 0].mean()), "modele", len(v), j, nt)
                self.note("space_creation", e, float(v[:, 0][v[:, 0] > 0].sum()), "modele", len(v), j, "somme des gains positifs, en points")
                self.note("space_created_for_teammates", e, float(v[:, 1].mean()), "modele", len(v), j, "variation moyenne du contrôle utile des partenaires quand il se déplace ; même hypothèse")

    def decisions(self):
        """Compare la passe choisie aux autres partenaires visibles. Une option vue sur un écran n'est pas une option vue par le joueur."""
        self.D = []
        for e in EQ:
            for p in self.locp[e]:
                if p["type"] != "passe" or p["resultat"] == "non_visible" or p["adv"] is None:
                    continue
                i = self.instant(p["t"])
                A, _, na = self.cadre(e, i)
                k = [q for q, n in enumerate(na) if n != p["joueur"]]
                if len(k) < 7:
                    continue
                O = M.options_de_passe(p["A"], A[k], p["adv"])
                for o in O:
                    o["joueur"] = na[k[o["i"]]]
                    o["vers"] = A[k[o["i"]]].round(1).tolist()
                ch = next((o for o in O if o["joueur"] == p["destinataire"]), None)
                if ch is None or len(O) < 4:
                    continue
                m = max(O, key=lambda o: o["valeur"])
                self.D.append(dict(id=p["id"], t=p["t"], equipe=e, joueur=p["joueur"], choisi=ch["joueur"], p=ch["p"], valeur=ch["valeur"], meilleur=m["joueur"], p_meilleur=m["p"], valeur_meilleur=m["valeur"], regret=m["valeur"] - ch["valeur"], resultat=p["resultat"],
                                   depart=p["A"].round(1).tolist(), options=O, adv=p["adv"].round(1).tolist(), rang=1 + sum(o["valeur"] > ch["valeur"] for o in O), avant=sum(o["avance"] > 2 and o["p"] >= self.r["option_probabilite"] for o in O),
                                   arriere=sum(o["avance"] < -2 and o["p"] >= self.r["option_probabilite"] for o in O), ouvertes=sum(o["p"] >= self.r["option_probabilite"] for o in O)))
        nt = "modèle appris chez les professionnels, positions au moment de la passe ; ne dit pas ce que le joueur a vu"
        for e, j in [(e, "") for e in EQ] + [(q[0], q[1]) for q in self.liste]:
            Z = [d for d in self.D if d["equipe"] == e and (not j or d["joueur"] == j)]
            if len(Z) < (10 if not j else 3):
                continue
            g = lambda cle, c, note=nt, nat="modele": self.note(cle, e, float(np.mean([d[c] for d in Z])), nat, len(Z), j, note)
            g("available_options", "ouvertes", f"partenaires atteignables à {100 * self.r['option_probabilite']:.0f} % ou plus")
            g("forward_options", "avant", "parmi elles, à plus de 2 m devant")
            g("backward_options", "arriere", "parmi elles, à plus de 2 m derrière")
            g("chosen_option_value", "valeur")
            g("best_option_value", "valeur_meilleur")
            g("decision_regret", "regret", "écart moyen, en buts, avec la meilleure option du modèle ; " + nt)
            self.note("decision_consistency", e, float(np.std([d["regret"] for d in Z])), "modele", len(Z), j, "écart-type du regret : bas = choix réguliers")
            self.part("forward_option_recognition_proxy", e, sum(d["avant"] > 0 and next(o["avance"] for o in d["options"] if o["joueur"] == d["choisi"]) > 2 for d in Z), sum(d["avant"] > 0 for d in Z), "modele", j, "")

    def annotees(self, dico):
        """mesures_annotees.csv : mesures relevées à la main dans la vidéo, pour les entrées « annotation » du dictionnaire."""
        for n, l in enumerate(st.lire(self.d / "mesures_annotees.csv", ["cle", "equipe", "joueur", "valeur", "n", "note"], True), 2):
            st.exiger(l["cle"] in dico and dico[l["cle"]]["statut"] == "annotation", f"mesures_annotees.csv ligne {n} : {l['cle']} n'est pas une mesure à annoter")
            st.exiger(l["equipe"] in EQ and l["note"], f"mesures_annotees.csv ligne {n} : équipe inconnue ou note vide (dire quelles séquences ont été vues)")
            try:
                v = st.nb(l["valeur"], "")
            except st.Erreur:
                v = l["valeur"]
            k = st.nb(l["n"], f"mesures_annotees.csv ligne {n}")
            self.note(l["cle"], l["equipe"], v, "annotee", k, l["joueur"], l["note"])

    def tout(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            for f in ("structure", "espace", "zones", "possession", "creation", "pressing", "transitions", "reseau", "physique", "temps", "cpa", "joueurs", "sans_ballon", "decisions"):
                getattr(self, f)()
            import analytique_suite
            analytique_suite.tout(self)
        return self


# ================================================================ sorties

def lisible(v, u=""):
    if isinstance(v, str):
        return re.sub(r"(\d)\.(\d)", r"\1,\2", v)
    u = "" if u in ("nombre", "texte", "indice", "0 à 1", "") else " " + u
    if v == 0:
        return "0" + u
    if isinstance(v, int):
        return f"{v:,}".replace(",", " ") + u
    return f"{v:.{4 if abs(v) < .01 else 3 if abs(v) < 1 else 1}f}".replace(".", ",") + u


def cmd_calculer(a):
    import metriques
    x = Match(a.dossier).tout()
    if "individuel" in x.m:  # équipe sans détail par joueur : ni liste, ni réseau nominatif, ni décision attribuée
        x.liste = [l for l in x.liste if st.montre(x.m, l[0], l[1])]
        x.D = [q for q in x.D if st.montre(x.m, q["equipe"], q["joueur"])]
        x.R = {e: r for e, r in x.R.items() if e in x.m["individuel"]}
    dico = metriques.lire()
    x.annotees(dico)
    inconnues = {o["cle"] for o in x.out} - set(dico)
    st.exiger(not inconnues, f"mesures absentes du dictionnaire : {', '.join(sorted(inconnues))}")
    # ce qui aurait pu être calculé et ne l'a pas été : dire ce qui manque
    absents = []
    for c, l in dico.items():
        if l["statut"] == "calculé":
            for e in EQ:
                if "équipe" in l["niveau"] and (c, e, "") not in x.vus:
                    absents.append({"cle": c, "equipe": e, "joueur": "", "valeur": None, "nature": "indisponible", "n": None, "note": "il manque : " + l["donnees"]})
            if "joueur" in l["niveau"]:
                for e, j, _ in x.liste:
                    if (c, e, j) not in x.vus:
                        absents.append({"cle": c, "equipe": e, "joueur": j, "valeur": None, "nature": "indisponible", "n": None, "note": "il manque : " + l["donnees"]})
    S = {"version": M.VERSION, "titre": x.m.get("titre", ""), "equipes": {e: x.m["equipes"][e]["nom"] for e in EQ}, "regles": x.r, "couverture": {"duree_positions_s": round(len(x.t) * x.dt, 1), "actions": len(x.ev), "ballon_reconstruit_pct": round(100 * x.couverture_ballon)},
         "joueurs": [dict(equipe=e, joueur=j, role=r) for e, j, r in x.liste], "mesures": x.out + absents, "series": x.series, "decisions": x.D, "courses": getattr(x, "courses", []),
         "contextes": x.contextes, "pressions": [dict(p, lieu=p["lieu"].round(1).tolist()) for p in x.pressions], "reseau": {e: dict(noms=r["noms"], passes=r["W"].tolist(), xt=r["X"].round(4).tolist()) for e, r in x.R.items()}}
    (x.d / "analytique.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)), encoding="utf-8")
    with open(x.d / "analytique.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow("mesure,nom,module,equipe,joueur,valeur,unite,nature,effectif,note".split(","))
        for o in x.out + absents:
            l = dico[o["cle"]]
            w.writerow([o["cle"], l["nom"], l["module"], S["equipes"][o["equipe"]], o["joueur"], "" if o["valeur"] is None else o["valeur"], l["unite"], o["nature"], "" if o["n"] is None else o["n"], o["note"]])
    n = Counter(o["nature"] for o in x.out + absents)
    print(f"{len(x.out)} mesures écrites ({', '.join(f'{k} {v}' for k, v in n.items() if k != 'indisponible')}), {n['indisponible']} indisponibles avec la donnée manquante.")
    print(f"Positions : {S['couverture']['duree_positions_s']} s. Ballon reconstruit sur {S['couverture']['ballon_reconstruit_pct']} % du temps. Écrit : analytique.json, analytique.csv")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    for c in ("calculer", "rapport", "rejeu"):
        s.add_parser(c).add_argument("dossier")
    a = p.parse_args(argv)
    try:
        if a.cmd == "calculer":
            cmd_calculer(a)
        else:
            import analytique_rendu
            getattr(analytique_rendu, a.cmd)(Path(a.dossier))
    except (st.Erreur, M.ModeleAbsent, KeyError) as e:
        print("ERREUR :", f"champ manquant : {e}" if isinstance(e, KeyError) else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
