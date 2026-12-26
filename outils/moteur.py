#!/usr/bin/env python3
"""Football Analytics Engine : calculs purs, sans fichier ni interface. Numpy seul.

Repère commun : terrain 105 x 68 m, l'équipe analysée attaque vers la droite, but adverse en (105, 34).
Chaque modèle appris vit dans modeles/appris/*.json avec ses données d'origine et ses erreurs mesurées.
Un modèle absent lève ModeleAbsent : aucune valeur de remplacement n'est jamais produite.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

VERSION = "1.0"
X, Y = 105., 68.
BUT = np.array([X, Y / 2])
APPRIS = Path(__file__).resolve().parents[1] / "modeles" / "appris"
SURFACE = (X - 16.5, Y / 2 - 20.16, Y / 2 + 20.16)
COULOIRS = (0, Y / 2 - 20.16, Y / 2 - 9.16, Y / 2 + 9.16, Y / 2 + 20.16, Y)  # aile, demi-espace, axe, demi-espace, aile
NOMS_COULOIRS = ("aile gauche", "demi-espace gauche", "axe", "demi-espace droit", "aile droite")
ZONE14 = (X * 4 / 6, X - 16.5, Y / 3, 2 * Y / 3)


class ModeleAbsent(Exception):
    pass


# ================================================================ outils statistiques

def sigmoide(z):
    return 1 / (1 + np.exp(-np.clip(z, -35, 35)))


@lru_cache(None)
def modele(nom):
    f = APPRIS / f"{nom}.json"
    if not f.exists():
        raise ModeleAbsent(f"modèle {nom} absent : lancer outils/entrainer.py")
    return json.loads(f.read_text(encoding="utf-8"))


def predire(nom, F):
    m = modele(nom)
    F = np.atleast_2d(np.asarray(F, float))
    if F.shape[1] != len(m["variables"]):
        raise ValueError(f"{nom} : {len(m['variables'])} variables attendues, {F.shape[1]} reçues")
    return sigmoide(m["constante"] + ((F - np.array(m["moyenne"])) / np.array(m["ecart"])) @ np.array(m["poids"]))


def ajuster_logistique(F, y, ridge=1.0, tours=40):
    """Régression logistique (Newton, pénalité L2). Renvoie constante, poids, moyenne, écart."""
    F, y = np.asarray(F, float), np.asarray(y, float)
    mu, sd = F.mean(0), F.std(0)
    sd = np.where(sd < 1e-9, 1, sd)
    Z = np.column_stack([np.ones(len(F)), (F - mu) / sd])
    w = np.zeros(Z.shape[1])
    w[0] = math.log(max(y.mean(), 1e-6) / max(1 - y.mean(), 1e-6))
    R = ridge * np.eye(len(w))
    R[0, 0] = 0
    for _ in range(tours):
        p = sigmoide(Z @ w)
        pas = np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + R, Z.T @ (p - y) + R @ w)
        w -= pas
        if np.abs(pas).max() < 1e-7:
            break
    return float(w[0]), w[1:], mu, sd


def auc(y, p):
    """Probabilité qu'un cas positif reçoive une prédiction plus haute qu'un cas négatif."""
    y, p = np.asarray(y, bool), np.asarray(p, float)
    u, inv, n = np.unique(p, return_inverse=True, return_counts=True)
    rang = (np.cumsum(n) - (n - 1) / 2)[inv]
    a, b = y.sum(), (~y).sum()
    return float((rang[y].sum() - a * (a + 1) / 2) / (a * b)) if a and b else float("nan")


def wilson(k, n, z=1.96):
    """Intervalle à 95 % d'une proportion. Utile dès que l'effectif est petit."""
    if not n:
        return None
    p, d = k / n, 1 + z * z / n
    c, e = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0., (c - e) / d), min(1., (c + e) / d)


def points_attendus(xg_nous, xg_adverse):
    """xPts : loi exacte du nombre de buts si chaque tir est indépendant (Poisson-binomiale)."""
    def loi(ps):
        q = np.array([1.])
        for p in ps:
            q = np.convolve(q, [1 - p, p])
        return q
    M = np.outer(loi(xg_nous), loi(xg_adverse))
    g, n, d = float(np.tril(M, -1).sum()), float(np.trace(M)), float(np.triu(M, 1).sum())
    return {"victoire": g, "nul": n, "defaite": d, "xpts": 3 * g + n}


# ================================================================ variables des modèles (partagées avec entrainer.py)

def angle_but(x, y):
    dx, dy = np.maximum(X - np.asarray(x, float), .1), np.asarray(y, float) - Y / 2
    return np.arctan2(7.32 * dx, dx ** 2 + dy ** 2 - 3.66 ** 2) % math.pi


def distance_but(x, y):
    return np.hypot(X - np.asarray(x, float), np.asarray(y, float) - Y / 2)


V_TIR = ["distance", "log_distance", "angle", "tete", "tete_x_distance", "coup_franc", "pression"]


def f_tir(x, y, tete=0, coup_franc=0, pression=0):
    d = distance_but(x, y)
    return np.stack(np.broadcast_arrays(d, np.log(d + 1), angle_but(x, y), tete, tete * d, coup_franc, pression), -1).astype(float)


V_TIR_POS = V_TIR + ["defenseurs_dans_le_cone", "defenseur_le_plus_proche", "gardien_ecart_a_l_axe_de_tir", "gardien_distance_au_but", "gardien_absent"]


def contexte_tir(x, y, D, G):
    """Défenseurs dans le triangle ballon-poteaux, plus proche défenseur, placement du gardien."""
    p = np.array([x, y], float)
    D = np.asarray(D, float).reshape(-1, 2)
    a, b = np.array([X, Y / 2 - 3.66]), np.array([X, Y / 2 + 3.66])
    cr = lambda u, v, w: (v[0] - u[0]) * (w[..., 1] - u[1]) - (v[1] - u[1]) * (w[..., 0] - u[0])
    n, pres = 0, 10.
    if len(D):
        s = np.stack([cr(p, a, D), cr(a, b, D), cr(b, p, D)])
        n = int(((s >= 0).all(0) | (s <= 0).all(0)).sum())
        pres = min(10., float(np.hypot(*(D - p).T).min()))
    if G is None:
        return [n, pres, 0., 0., 1.]
    G = np.asarray(G, float)
    u = (BUT - p) / max(np.hypot(*(BUT - p)), .1)
    return [n, pres, min(10., abs(float(u[0] * (G - p)[1] - u[1] * (G - p)[0]))), min(20., float(np.hypot(*(G - BUT)))), 0.]


V_PASSE = ["longueur", "longueur2", "vers_l_avant", "depart_x", "arrivee_x", "arrivee_x2", "ecart_axe_arrivee", "arrivee_dans_surface", "haute", "pression", "haute_x_longueur"]


def f_passe(x, y, x2, y2, haute=0, pression=0):
    x, y, x2, y2 = (np.asarray(v, float) for v in (x, y, x2, y2))
    L = np.hypot(x2 - x, y2 - y)
    s = (x2 > SURFACE[0]) & (y2 > SURFACE[1]) & (y2 < SURFACE[2])
    return np.stack(np.broadcast_arrays(L, L ** 2 / 100, (x2 - x) / np.maximum(L, 1), x, x2, x2 ** 2 / 100, np.abs(y2 - Y / 2), s, haute, pression, haute * L), -1).astype(float)


V_PASSE_POS = V_PASSE[:8] + ["adversaires_sur_la_ligne", "marge_sur_la_ligne", "adversaire_du_receveur", "adversaire_du_passeur"]


def contexte_passe(a, b, adv):
    """Adversaires proches de la trajectoire, marge d'interception, liberté du receveur et du passeur."""
    a, b, adv = np.asarray(a, float), np.asarray(b, float), np.asarray(adv, float).reshape(-1, 2)
    if not len(adv):
        return [0., 10., 10., 10.]
    v = b - a
    L = max(float(np.hypot(*v)), .1)
    s = np.clip((adv - a) @ v / L ** 2, 0, 1)
    d = np.hypot(*(adv - (a + s[:, None] * v)).T)
    interieur = (s > .05) & (s < .95)
    marge = np.where(interieur, d - .33 * s * L, 10)  # un adversaire à 5 m/s face à un ballon à 15 m/s
    return [float((interieur & (d < 2)).sum()), float(np.clip(marge.min(), -10, 10)), min(10., float(np.hypot(*(adv - b).T).min())), min(10., float(np.hypot(*(adv - a).T).min()))]


def f_passe_pos(a, b, adv):
    return np.concatenate([f_passe(a[0], a[1], b[0], b[1])[:8], contexte_passe(a, b, adv)])


V_ETAT = ["x", "x2", "ecart_axe", "distance_but", "angle", "pression", "avance_action_precedente", "vitesse_du_jeu", "meme_equipe_avant"]


def f_etat(x, y, pression=0, avance=0, vitesse=0, meme=1):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return np.stack(np.broadcast_arrays(x, x ** 2 / 100, np.abs(y - Y / 2), distance_but(x, y), angle_but(x, y), pression,
                                        np.clip(avance, -40, 40), np.clip(vitesse, -15, 15), meme), -1).astype(float)


V_CADRE = ["distance", "ecart_au_centre", "hauteur", "ecart_x_hauteur", "tete"]


def f_cadre(x, y, cadre_y, cadre_z, tete=0):
    """cadre_y : écart au centre du but en mètres. cadre_z : hauteur du ballon en mètres."""
    c, z = np.abs(np.asarray(cadre_y, float)), np.asarray(cadre_z, float)
    return np.stack(np.broadcast_arrays(distance_but(x, y), c, z, c * z, tete), -1).astype(float)


# ================================================================ valeurs

def xg(x, y, tete=0, coup_franc=0, pression=0, penalty=False, defenseurs=None, gardien=None):
    if penalty:
        return float(modele("xg")["penalty"])
    f = f_tir(x, y, tete, coup_franc, pression)
    if defenseurs is None:
        return float(predire("xg", f)[0])
    return float(predire("xg_positions", np.concatenate([f, contexte_tir(x, y, defenseurs, gardien)]))[0])


def grille(nom, x, y):
    """Valeur d'une grille apprise (xT, danger de perte), interpolée entre centres de cases."""
    G = _grille(nom)
    n, m = G.shape
    u = np.clip(np.asarray(x, float) / X * n - .5, 0, n - 1)
    v = np.clip(np.asarray(y, float) / Y * m - .5, 0, m - 1)
    i, j = np.minimum(u.astype(int), n - 2), np.minimum(v.astype(int), m - 2)
    a, b = u - i, v - j
    return (1 - a) * (1 - b) * G[i, j] + a * (1 - b) * G[i + 1, j] + (1 - a) * b * G[i, j + 1] + a * b * G[i + 1, j + 1]


@lru_cache(None)
def _grille(nom):
    return np.array(modele(nom)["grille"])


def xt(x, y):
    return grille("xt", x, y)


def danger_perte(x, y):
    """Buts attendus de l'adversaire dans les 15 s qui suivent une perte à cet endroit."""
    return grille("danger_perte", x, y)


def resoudre_xt(tir, but, bouge, T, tours=200):
    """xT(z) = P(tir) P(but | tir) + P(bouger) somme P(z' | bouger) xT(z'). T ne somme pas à 1 : le reste est une perte."""
    v = np.zeros(len(tir))
    for _ in range(tours):
        w = tir * but + bouge * (T @ v)
        if np.abs(w - v).max() < 1e-10:
            break
        v = w
    return w


def valeur_action(a, b, p=None, reussie=None):
    """Valeur nette en buts : gain de menace si ça passe, danger de la perte si ça échoue.

    Avec p : valeur attendue avant l'action. Avec reussie : valeur constatée après.
    """
    gain, cout = float(xt(*b) - xt(*a)), -float(xt(*a)) - float(danger_perte(*b))
    q = p if reussie is None else float(bool(reussie))
    return q * gain + (1 - q) * cout


def vaep(avant, apres, reussie):
    """VAEP simplifié : variation de P(marquer) moins variation de P(encaisser), sur les 10 actions suivantes.

    avant : f_etat de l'équipe qui agit. apres : f_etat de l'équipe qui tient le ballon ensuite, dans SON repère.
    Action ratée : le ballon est à l'adversaire, ses chances de marquer deviennent nos risques d'encaisser.
    """
    m0, e0, m1, e1 = (predire(n, f) for f in (avant, apres) for n in ("vaep_marquer", "vaep_encaisser"))
    ok = np.asarray(reussie, bool)
    return (np.where(ok, m1, e1) - m0) - (np.where(ok, e1, m1) - e0)


# ================================================================ zones et actions

def couloir(y):
    return int(np.clip(np.searchsorted(COULOIRS, y, "right") - 1, 0, 4))


def zone(x, y):
    return ("tiers défensif", "tiers médian", "tiers offensif")[int(np.clip(x / X * 3, 0, 2))] + ", " + NOMS_COULOIRS[couloir(y)]


def dans_surface(x, y):
    return x >= SURFACE[0] and SURFACE[1] <= y <= SURFACE[2]


def dans_zone14(x, y):
    return ZONE14[0] <= x < ZONE14[1] and ZONE14[2] <= y <= ZONE14[3]


def progressif(a, b):
    """Rapproche le ballon du but d'au moins 30 m (deux points dans son camp), 15 m (changement de camp), 10 m (camp adverse)."""
    g = float(distance_but(*a) - distance_but(*b))
    return g >= (30 if a[0] < X / 2 and b[0] < X / 2 else 10 if a[0] >= X / 2 and b[0] >= X / 2 else 15)


def renversement(a, b, seuil=.5):
    return abs(b[1] - a[1]) >= seuil * Y


def lignes(h, kmax=4):
    """Découpe les joueurs de champ en 3 ou 4 lignes, du plus bas au plus haut. Renvoie groupes et netteté (0 à 1)."""
    o = np.argsort(h)
    s = np.asarray(h, float)[o]
    n = len(s)
    if n < 7:
        return None
    tot = ((s - s.mean()) ** 2).sum()
    from itertools import combinations
    best = {}
    for k in range(3, kmax + 1):
        for c in combinations(range(1, n), k - 1):
            g = np.split(s, c)
            if len(g[0]) < 2 or len(g[0]) > 6 or max(map(len, g)) > 6:
                continue
            e = sum(((q - q.mean()) ** 2).sum() for q in g)
            if k not in best or e < best[k][0]:
                best[k] = (e, c)
    if not best:
        return None
    k = 3
    if 4 in best and 3 in best and best[4][0] < .45 * best[3][0]:  # une 4e ligne doit vraiment expliquer plus
        k = 4
    k = k if k in best else min(best)
    e, c = best[k]
    return {"groupes": [list(map(int, q)) for q in np.split(o, c)], "hauteurs": [float(q.mean()) for q in np.split(s, c)],
            "systeme": "-".join(str(len(q)) for q in np.split(s, c)), "nettete": float(1 - e / tot) if tot else 0.}


def lignes_cassees(a, b, adv, marge=8.):
    """Lignes adverses dépassées par le ballon, entre des joueurs de la ligne ou à moins de marge mètres de son bord."""
    g = lignes([p[0] for p in adv])
    if not g:
        return None
    n = 0
    for k in g["groupes"]:
        q = adv[k]
        h = q[:, 0].mean()
        if a[0] < h - .5 and b[0] > h + .5:
            y = a[1] + (b[1] - a[1]) * (h - a[0]) / (b[0] - a[0])
            n += q[:, 1].min() - marge <= y <= q[:, 1].max() + marge
    return int(n)


def elimines(a, b, adv):
    """Packing : adversaires placés entre le ballon et leur but avant l'action, plus après."""
    x = np.asarray(adv)[:, 0]
    return int((x > a[0]).sum() - (x > b[0]).sum())


# ================================================================ structure et espace

def enveloppe(P):
    P = np.unique(np.asarray(P, float), axis=0)
    if len(P) < 3:
        return P, 0.
    def demi(Q):
        h = []
        for q in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h
    H = np.array(demi(P)[:-1] + demi(P[::-1])[:-1])
    x, y = H.T
    return H, float(abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2)


def structure(P):
    """Forme d'un bloc de joueurs de champ, à un instant."""
    P = np.asarray(P, float)
    c = P.mean(0)
    H, s = enveloppe(P)
    r = {"largeur": float(np.ptp(P[:, 1])), "profondeur": float(np.ptp(P[:, 0])), "surface": s, "centre_x": float(c[0]), "centre_y": float(c[1]),
         "etirement": float(np.hypot(*(P - c).T).mean()), "equilibre_lateral": float((P[:, 1] > Y / 2).mean() - .5), "enveloppe": H}
    g = lignes(P[:, 0])
    if g:
        h = g["hauteurs"]
        r.update(systeme=g["systeme"], nettete=g["nettete"], ligne_basse=h[0], ligne_haute=h[-1], ligne_mediane=float(np.mean(h[1:-1])), interligne=float(np.diff(h).mean()),
                 intraligne=float(np.mean([np.diff(np.sort(P[k][:, 1])).mean() for k in g["groupes"] if len(k) > 1])), dernier=float(P[:, 0].min()))
    return r


def mailles(nx=50, ny=32):
    gx, gy = (np.arange(nx) + .5) * X / nx, (np.arange(ny) + .5) * Y / ny
    return np.stack(np.meshgrid(gx, gy, indexing="ij"), -1).reshape(-1, 2)


def voronoi(P, G=None, poids=None):
    """Surface de terrain la plus proche de chaque joueur (m²). Géométrie pure, pas une probabilité."""
    G = mailles(105, 68) if G is None else G
    D = np.hypot(G[:, None, 0] - P[None, :, 0], G[:, None, 1] - P[None, :, 1])
    q = (D / (1 if poids is None else np.asarray(poids))).argmin(1)
    return np.bincount(q, minlength=len(P)) * X * Y / len(G), q


CONTROLE = {"reaction": .7, "vmax": 5., "ballon": 15., "lambda": 4.3, "sigma": .45, "dt": .05, "duree": 6.}


def controle(PA, VA, PB, VB, ballon=None, G=None, par=CONTROLE):
    """Pitch control d'après Spearman (2018), forme publique de Friends of Tracking.

    Probabilité que A (puis chaque joueur de A) contrôle un ballon joué vers chaque case.
    Vitesse inconnue : considérée nulle. Gardien absent du suivi : la zone devant son but est fausse.
    """
    G = mailles() if G is None else G
    P, V = np.concatenate([PA, PB]), np.nan_to_num(np.concatenate([VA, VB]))
    r = P + V * par["reaction"]
    T = par["reaction"] + np.hypot(G[:, None, 0] - r[None, :, 0], G[:, None, 1] - r[None, :, 1]) / par["vmax"]
    t0 = np.zeros(len(G)) if ballon is None else np.hypot(*(G - np.asarray(ballon)).T) / par["ballon"]
    t0 = np.maximum(t0, T.min(1) - 1.5)  # avant, personne n'y est : rien à intégrer
    C, reste = np.zeros_like(T), np.ones(len(G))
    k = math.pi / math.sqrt(3) / par["sigma"]
    for s in np.arange(0, par["duree"], par["dt"]):
        d = reste[:, None] * sigmoide(k * ((t0 + s)[:, None] - T)) * par["lambda"] * par["dt"]
        tot = d.sum(1)
        f = np.minimum(1, reste / np.maximum(tot, 1e-12))
        C += d * f[:, None]
        reste = np.maximum(0, 1 - C.sum(1))
        if reste.max() < .005:
            break
    C /= np.maximum(C.sum(1, keepdims=True), 1e-9)
    n = len(PA)
    return C[:, :n].sum(1), C[:, :n], C[:, n:]


def valeur_espace(C, G):
    """Contrôle pondéré par la menace de la zone (EPV simplifié, sans ballon). Unité : buts x part de contrôle."""
    w = xt(G[:, 0], G[:, 1])
    return float((C * w).sum() / w.sum())


def options_de_passe(a, partenaires, adv):
    """Pour chaque partenaire visible : P(réussite), gain, danger, valeur attendue nette."""
    o = []
    for i, b in enumerate(np.asarray(partenaires, float)):
        L = float(np.hypot(*(b - a)))
        if L < 3 or L > 60:
            continue
        p = float(predire("xpasse_positions", f_passe_pos(a, b, adv))[0])
        o.append({"i": i, "p": p, "gain": float(xt(*b) - xt(*a)), "danger": float(danger_perte(*b)), "valeur": valeur_action(a, b, p), "avance": float(b[0] - a[0]), "longueur": L})
    return o


# ================================================================ réseau de passes

def reseau(W):
    """W[i, j] : passes réussies de i vers j. Mesures de graphe, par joueur et pour l'équipe."""
    W = np.asarray(W, float).copy()
    np.fill_diagonal(W, 0)
    n, tot = len(W), W.sum()
    if n < 3 or not tot:
        return None
    B, U = (W > 0).astype(float), W + W.T
    A = (U > 0).astype(float)
    # plus courts chemins : une relation fréquente est « courte »
    D = np.where(W > 0, 1 / np.maximum(W, 1e-9), np.inf)
    inter, proche = np.zeros(n), np.zeros(n)
    for s in range(n):
        d, sig, pred, vus, ordre = np.full(n, np.inf), np.zeros(n), [[] for _ in range(n)], set(), []
        d[s], sig[s] = 0, 1
        while len(vus) < n:
            u = min((i for i in range(n) if i not in vus), key=lambda i: d[i])
            if not np.isfinite(d[u]):
                break
            vus.add(u)
            ordre.append(u)
            for v in range(n):
                e = d[u] + D[u, v]
                if v in vus or not np.isfinite(e):
                    continue
                if e < d[v] - 1e-12:
                    d[v], sig[v], pred[v] = e, sig[u], [u]
                elif abs(e - d[v]) <= 1e-12:
                    sig[v] += sig[u]
                    pred[v].append(u)
        dep = np.zeros(n)
        for v in reversed(ordre):
            for u in pred[v]:
                dep[u] += sig[u] / sig[v] * (1 + dep[v])
            if v != s:
                inter[v] += dep[v]
        r = np.isfinite(d) & (d > 0)
        proche[s] = (r.sum() / (n - 1)) * r.sum() / d[r].sum() if r.any() else 0
    # vecteur propre et PageRank
    e = np.ones(n) / n
    for _ in range(500):
        e2 = U @ e + 1e-9 * e
        e2 /= np.linalg.norm(e2)
        if np.abs(e2 - e).max() < 1e-10:
            break
        e = e2
    M = np.where(W.sum(1, keepdims=True) > 0, W / np.maximum(W.sum(1, keepdims=True), 1e-9), 1 / n)
    pr = np.ones(n) / n
    for _ in range(500):
        pr2 = .15 / n + .85 * pr @ M
        if np.abs(pr2 - pr).max() < 1e-12:
            break
        pr = pr2
    deg = A.sum(1)
    tri = np.diag(A @ A @ A) / 2
    cl = np.where(deg > 1, 2 * tri / np.maximum(deg * (deg - 1), 1), 0)
    com, q = communautes(U)
    p = W[W > 0] / tot
    parts = (W.sum(1) + W.sum(0)) / (2 * tot)
    return {"degre": deg, "degre_entrant": B.sum(0), "degre_sortant": B.sum(1), "degre_pondere": W.sum(0) + W.sum(1), "intermediarite": inter / max((n - 1) * (n - 2), 1),
            "proximite": proche, "vecteur_propre": e2, "pagerank": pr, "triangles": tri, "regroupement": cl, "communautes": com,
            "densite": float(B.sum() / (n * (n - 1))), "reciprocite": float((B * B.T).sum() / B.sum()), "triangles_equipe": float(np.trace(A @ A @ A) / 6),
            "regroupement_moyen": float(cl.mean()), "modularite": q, "connexite": float(np.isfinite(_atteint(B)).mean()),
            "dependance": float(parts.max()), "concentration": float((parts ** 2).sum()),
            "previsibilite": float(1 + (p * np.log(p)).sum() / math.log(n * (n - 1))) if len(p) > 1 else 1., "part": parts}


def _atteint(B):
    R = np.eye(len(B)) + B
    for _ in range(len(B)):
        R = np.minimum(1, R @ R)
    return np.where(R > 0, 1, np.inf)


def communautes(U):
    """Regroupement glouton qui maximise la modularité (Newman)."""
    n, m2 = len(U), U.sum()
    k = U.sum(1)
    q = lambda c: float(sum(U[np.ix_(g, g)].sum() / m2 - (k[g].sum() / m2) ** 2 for g in c))
    C = [[i] for i in range(n)]
    cur = q(C)
    while len(C) > 1:
        best = max(((q([g for x, g in enumerate(C) if x not in (i, j)] + [C[i] + C[j]]), i, j) for i in range(len(C)) for j in range(i)), key=lambda z: z[0])
        if best[0] <= cur + 1e-12:
            break
        cur, i, j = best
        C = [g for x, g in enumerate(C) if x not in (i, j)] + [C[i] + C[j]]
    return C, cur


# ================================================================ mouvement

def lisser(a, dt, sigma=.4):
    n = max(1, int(round(3 * sigma / dt)))
    g = np.exp(-.5 * (np.arange(-n, n + 1) * dt / sigma) ** 2)
    g /= g.sum()
    k = min(n, len(a) - 1)
    return np.stack([np.convolve(np.pad(np.pad(c, k, mode="reflect", reflect_type="odd"), n - k, mode="edge"), g, "valid") for c in a.T], 1)


def physique(segments, zones=(7, 14, 19.8, 25.2), acc=2.5, dec=-2.5, duree=.6, sprint=25.2, sprint_s=1., intense=19.8):
    """segments : liste de (t, xy) continus. Distances par zone, courses intenses, sprints, accélérations, pointes."""
    r = {"distance": 0., "duree": 0., "zones": np.zeros(len(zones) + 1), "vmax": 0., "sprints": [], "courses_hi": [], "accelerations": 0, "decelerations": 0, "vitesses": [], "lieux_acc": [], "lieux_dec": []}
    cumul = []
    for t, xy in segments:
        dt = float(np.median(np.diff(t)))
        s = lisser(xy, dt)
        q = np.diff(t)
        v = np.hypot(*np.diff(s, axis=0).T) / q
        d = np.where(v > .25, v * q, 0)
        r["distance"] += float(d.sum())
        r["duree"] += float(t[-1] - t[0])
        np.add.at(r["zones"], np.searchsorted(zones, v * 3.6, "right"), d)
        r["vitesses"].append(v * 3.6)
        cumul.append((t[1:], d))
        u = max(1, int(round(1 / dt)))
        if len(v) >= u:
            r["vmax"] = max(r["vmax"], float(np.convolve(v, np.ones(u) / u, "valid").max()) * 3.6)
        def periodes(m, mini):
            b = np.flatnonzero(np.diff(np.concatenate([[0], m.astype(int), [0]])))
            return [(i, j) for i, j in zip(b[::2], b[1::2]) if q[i:j].sum() >= mini - 1e-6]
        for cle, seuil, mini in (("sprints", sprint, sprint_s), ("courses_hi", intense, sprint_s)):
            r[cle] += [dict(debut=float(t[i]), fin=float(t[j]), distance=float(d[i:j].sum()), depart=s[i], arrivee=s[j]) for i, j in periodes(v * 3.6 >= seuil, mini)]
        a = np.gradient(v, dt) if len(v) > 2 else np.zeros(len(v))
        for cle, lieu, m in (("accelerations", "lieux_acc", a >= acc), ("decelerations", "lieux_dec", a <= dec)):
            P = periodes(m, duree)
            r[cle] += len(P)
            r[lieu] += [(float(t[i]), s[i]) for i, _ in P]
    r["vitesses"] = np.concatenate(r["vitesses"]) if r["vitesses"] else np.zeros(0)
    r["cumul"] = cumul
    return r


def pointe(cumul, fenetre):
    """Plus grande distance dans une fenêtre glissante, en m/min. Rien si le suivi continu est plus court."""
    best = None
    for t, d in cumul:
        if len(t) and t[-1] - t[0] >= fenetre - .1:
            c = np.concatenate([[0], np.cumsum(d)])
            j = np.searchsorted(t, t + fenetre, "right")
            ok = t + fenetre <= t[-1] + .1
            if ok.any():
                best = max(best or 0, float((c[j] - c[np.arange(len(t))])[ok].max()) / fenetre * 60)
    return best


# ================================================================ profils et regroupements

def kmoyennes(F, k, graine=0, essais=10):
    """K-means et silhouette moyenne. Une silhouette sous 0,25 veut dire : pas de groupes nets."""
    F = np.asarray(F, float)
    g, best = np.random.default_rng(graine), None
    for _ in range(essais):
        C = [F[g.integers(len(F))]]
        for _ in range(k - 1):
            d = np.min([((F - c) ** 2).sum(1) for c in C], 0)
            C.append(F[g.choice(len(F), p=d / d.sum())] if d.sum() else F[g.integers(len(F))])
        C = np.array(C)
        for _ in range(100):
            q = ((F[:, None] - C[None]) ** 2).sum(2).argmin(1)
            N = np.array([F[q == i].mean(0) if (q == i).any() else C[i] for i in range(k)])
            if np.allclose(N, C):
                break
            C = N
        e = ((F - C[q]) ** 2).sum()
        if best is None or e < best[0]:
            best = (e, q, C)
    _, q, C = best
    D = np.sqrt(((F[:, None] - F[None]) ** 2).sum(2))
    s = []
    for i in range(len(F)):
        m = q == q[i]
        if m.sum() < 2:
            s.append(0.)
            continue
        a = D[i, m].sum() / (m.sum() - 1)
        b = min((D[i, q == c].mean() for c in set(q.tolist()) - {q[i]}), default=a)
        s.append((b - a) / max(a, b, 1e-9))
    return q, C, float(np.mean(s))


def similarite(F, i, minutes=None, mini=450):
    """Similarité cosinus de profils centrés-réduits. Refuse un échantillon trop court."""
    F = np.asarray(F, float)
    ok = np.ones(len(F), bool) if minutes is None else np.asarray(minutes) >= mini
    if not ok[i]:
        raise ValueError(f"temps de jeu insuffisant : {mini} minutes au moins")
    if ok.sum() < 10:
        raise ValueError("moins de 10 profils comparables : la similarité n'aurait pas de sens")
    Z = (F - F[ok].mean(0)) / np.where(F[ok].std(0) < 1e-9, 1, F[ok].std(0))
    c = Z @ Z[i] / np.maximum(np.linalg.norm(Z, axis=1) * np.linalg.norm(Z[i]), 1e-9)
    return sorted(((int(j), float(c[j])) for j in np.flatnonzero(ok) if j != i), key=lambda z: -z[1])


def fantome(P, j, phase):
    """Position de référence : place moyenne du joueur dans son équipe, dans la même phase de jeu.

    P : (temps, joueurs, 2) avec NaN. C'est son placement habituel, pas le bon placement.
    """
    autres = np.delete(P, j, 1)
    n = np.isfinite(autres[..., 0]).sum(1)
    ok = (n >= 7) & np.isfinite(P[:, j, 0])
    c = np.full((len(P), 2), np.nan)
    c[n >= 7] = np.nanmean(autres[n >= 7], 1)
    ref = np.full((len(P), 2), np.nan)
    for f in set(phase):
        m = ok & (np.asarray(phase) == f)
        if m.sum() > 5:
            ref[m] = c[m] + np.median(P[m, j] - c[m], 0)
    return ref
