#!/usr/bin/env python3
"""Habillage vidéo en mouvement : suivre des joueurs et dessiner sur le terrain.

  preparer VIDEO DOSSIER --debut 1:01 --fin 1:08 --ancre 1:02   images, grille de pointage, reglage.json
  image    DOSSIER --t 1:05 [--zone x0,y0,x1,y1]                image agrandie avec coordonnées
  suivre   DOSSIER                                             caméra + joueurs, planche de contrôle
  rendre   DOSSIER SORTIE.mp4 --controle-fait                   vidéo habillée

Les temps sont ceux de la vidéo source. Le suivi n'est pas infaillible : la planche
de contrôle se regarde AVANT le rendu. Mode d'emploi : modeles/habillage.md
"""
import argparse, hashlib, json, multiprocessing, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

try:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError as e:
    sys.exit(f"ERREUR : module absent ({e.name}). Installer : pip install -r outils/requirements-habillage.txt")

FPS = 25
W, H, BANDE = 1920, 1080, 39
ENCRE, BLANC, JAUNE = (12, 18, 24), (255, 255, 255), (255, 221, 64)
COULEURS = {"rouge": (255, 92, 72), "bleu": (120, 214, 255), "jaune": JAUNE, "blanc": BLANC,
            "orange": (255, 160, 60), "vert": (130, 240, 130), "violet": (200, 150, 255)}
EFFETS = {"anneau", "relier", "bloc", "demi_espaces", "zone", "phare", "trace", "fleche", "zoom"}
CONF_MIN = .012
VITESSE_MAX = 11.  # m/s : au-delà, le suivi a sauté sur quelqu'un d'autre


class Erreur(Exception):
    pass


def exiger(test, msg):
    if not test:
        raise Erreur(msg)


def sec(t):
    if isinstance(t, (int, float)):
        return float(t)
    s = 0.
    try:
        for p in str(t).split(":"):
            s = s * 60 + float(p)
    except ValueError:
        raise Erreur(f"temps illisible : {t}")
    return s


def hms(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def ap(M, p):
    return cv2.perspectiveTransform(np.asarray(p, float).reshape(-1, 1, 2), M).reshape(-1, 2)


def lire_reglage(d):
    f = Path(d) / "reglage.json"
    exiger(f.exists(), f"{f} absent : lancer d'abord preparer")
    try:
        r = json.loads(f.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise Erreur(f"reglage.json illisible : {e}")
    return r


def valider(r, effets=False):
    eq = r["equipes"]
    exiger(len(eq) == 2, "il faut deux équipes")
    for k, e in eq.items():
        exiger(e.get("trace") in COULEURS, f"équipe {k} : couleur de tracé inconnue ({', '.join(COULEURS)})")
    exiger(len(r["reperes"]) >= 4, "au moins 4 repères du terrain sont nécessaires (6 ou plus conseillés)")
    ids = [j["id"] for j in r["joueurs"]]
    exiger(ids, "aucun joueur pointé")
    exiger(len(set(ids)) == len(ids), "identifiant de joueur en double")
    for j in r["joueurs"]:
        exiger(j["equipe"] in eq, f"{j['id']} : équipe inconnue")
    for c in r.get("recalages", []):
        exiger(c["id"] in ids, f"recalage : joueur inconnu {c['id']}")
        exiger(r["debut"] <= sec(c["t"]) <= r["fin"], f"recalage de {c['id']} hors de l'extrait")
    if not effets:
        return
    exiger(r["passages"], "aucun passage à rendre")
    for p in r["passages"]:
        exiger(p.get("titre"), "chaque passage a besoin d'un titre")
        a, b = sec(p.get("debut", r["debut"])), sec(p.get("fin", r["fin"]))
        exiger(r["debut"] <= a < b <= r["fin"], f"« {p['titre']} » : début ou fin hors de l'extrait")
        exiger(.2 <= p.get("vitesse", 1) <= 1, f"« {p['titre']} » : vitesse entre 0.2 et 1")
        for x in p.get("arrets", []):
            exiger(a <= sec(x["t"]) <= b, f"« {p['titre']} » : arrêt hors du passage")
        for e in p["effets"]:
            exiger(e.get("type") in EFFETS, f"effet inconnu : {e.get('type')} (possibles : {', '.join(sorted(EFFETS))})")
            for i in e.get("joueurs", []):
                exiger(i in ids, f"effet {e['type']} : joueur inconnu {i}")
            if e["type"] in ("anneau", "relier", "phare", "trace", "zoom"):
                exiger(e.get("joueurs"), f"effet {e['type']} : préciser les joueurs")
            if e["type"] == "relier":
                exiger(len(e["joueurs"]) > 1, "relier : au moins deux joueurs")
            if e["type"] == "bloc":
                exiger(e.get("equipe") in eq, "bloc : équipe inconnue")
                exiger(sum(j["equipe"] == e["equipe"] for j in r["joueurs"]) >= 3, "bloc : au moins trois joueurs suivis")
            if e["type"] == "zone":
                exiger(len(e.get("points", [])) >= 3, "zone : au moins trois points [x, y] en mètres")
            if e["type"] == "fleche":
                exiger(all(v in ids or (isinstance(v, list) and len(v) == 2) for v in (e.get("de"), e.get("vers"))),
                       "fleche : « de » et « vers » sont un joueur ou un point [x, y] en mètres")


# ---------------------------------------------------------------- préparation

def grille(im, x0, y0, z):
    d = ImageDraw.Draw(im)
    pas = 50 if z >= 1.5 else 100
    f = police("SemiBold", 15)
    for x in range(int(x0) // pas * pas, int(x0 + im.width / z) + 1, pas):
        if x >= x0:
            X = (x - x0) * z
            d.line((X, 0, X, 12), fill=(255, 255, 0), width=2)
            d.text((X + 3, 10), str(x), font=f, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    for y in range(int(y0) // pas * pas, int(y0 + im.height / z) + 1, pas):
        if y >= y0:
            Y = (y - y0) * z
            d.line((0, Y, 12, Y), fill=(255, 255, 0), width=2)
            d.text((15, Y - 9), str(y), font=f, fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    return im


def nb_images(d):
    return len(list((Path(d) / "images").glob("*.jpg")))


def charger(d, i):
    f = cv2.imread(str(Path(d) / "images" / f"{i + 1:05d}.jpg"))
    exiger(f is not None, f"image {i} absente")
    return f


def numero(r, t, n):
    return min(n - 1, max(0, round((sec(t) - r["debut"]) * FPS)))


def cmd_preparer(a):
    v, d = Path(a.video), Path(a.dossier)
    exiger(v.exists(), f"vidéo absente : {v}")
    exiger(not (d / "reglage.json").exists(), f"{d}/reglage.json existe déjà")
    x, y, t = sec(a.debut), sec(a.fin), sec(a.ancre)
    exiger(x <= t <= y and y > x, "il faut debut <= ancre <= fin")
    exiger(y - x <= 30, "30 secondes au plus par action : au-delà, le suivi perd trop de joueurs")
    (d / "images").mkdir(parents=True, exist_ok=True)
    for vieux in (d / "images").glob("*.jpg"):
        vieux.unlink()
    (d / "camera.npz").unlink(missing_ok=True)
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(x), "-t", str(y - x), "-i", str(v), "-vf",
                        f"fps={FPS},scale='min(2560,iw)':-2", "-q:v", "2", str(d / "images" / "%05d.jpg")], capture_output=True, text=True)
    n = nb_images(d)
    exiger(r.returncode == 0 and n > 1, f"extraction impossible : {r.stderr.strip()[:300]}")
    reg = {"video": str(v), "debut": x, "fin": x + (n - 1) / FPS, "ancre": t, "terrain": [105, 68],
           "equipes": {"A": {"nom": "Équipe A", "trace": "rouge"}, "B": {"nom": "Équipe B", "trace": "bleu"}},
           "reperes": [], "joueurs": [], "recalages": [], "passages": []}
    (d / "reglage.json").write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    vue(d, t, None, d / "ancre.jpg")
    print(f"{n} images. Pointer les repères et les pieds des joueurs sur {d}/ancre.jpg "
          f"(agrandir : image {d} --t {a.ancre} --zone x0,y0,x1,y1), puis remplir reglage.json.")


def vue(d, t, zone, sortie):
    r = lire_reglage(d)
    f = charger(d, numero(r, t, nb_images(d)))
    x0, y0, x1, y1 = zone or (0, 0, f.shape[1], f.shape[0])
    exiger(0 <= x0 < x1 <= f.shape[1] and 0 <= y0 < y1 <= f.shape[0], f"zone hors de l'image {f.shape[1]}x{f.shape[0]}")
    z = min(4., 1900 / (x1 - x0)) if zone else 1.
    c = cv2.resize(f[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC)
    grille(Image.fromarray(c[..., ::-1]), x0, y0, z).save(sortie, quality=92)


def cmd_image(a):
    z = None
    if a.zone:
        try:
            z = [int(v) for v in a.zone.split(",")]
        except ValueError:
            raise Erreur("--zone : quatre entiers x0,y0,x1,y1")
        exiger(len(z) == 4, "--zone : quatre entiers x0,y0,x1,y1")
    s = a.sortie or Path(a.dossier) / f"vue-{hms(sec(a.t)).replace(':', '-')}.jpg"
    vue(a.dossier, a.t, z, s)
    print(s)


# ---------------------------------------------------------------- caméra

def camera(d, n, i0, masques):
    """Matrice image i -> image d'ancrage, par points fixes du décor. Gardée en mémoire : corriger un joueur ne la change pas."""
    cache, cle = Path(d) / "camera.npz", json.dumps([n, i0, masques])
    if cache.exists():
        z = np.load(cache)
        if str(z["cle"]) == cle:
            return list(z["C"]), int(z["faible"])
    sift = cv2.SIFT_create(3000, contrastThreshold=.02)
    bf = cv2.BFMatcher()

    def pts(i):
        g = cv2.cvtColor(charger(d, i), cv2.COLOR_BGR2GRAY)
        m = np.full(g.shape, 255, np.uint8)
        for x0, y0, x1, y1 in masques:
            m[y0:y1, x0:x1] = 0
        k, e = sift.detectAndCompute(g, m)
        return np.float32([q.pt for q in k]), e

    def lier(a, b):
        if a[1] is None or b[1] is None or len(a[0]) < 20 or len(b[0]) < 20:
            return None, 0
        q = [m[0] for m in bf.knnMatch(a[1], b[1], k=2) if len(m) == 2 and m[0].distance < .72 * m[1].distance]
        if len(q) < 20:
            return None, 0
        M, ok = cv2.findHomography(a[0][[x.queryIdx for x in q]], b[0][[x.trainIdx for x in q]], cv2.USAC_MAGSAC, 2.5, maxIters=5000)
        return M, 0 if M is None else int(ok.sum())

    ref = pts(i0)
    h, w = charger(d, i0).shape[:2]
    cles, faible = {i0: np.eye(3)}, 10 ** 6
    for suite in (list(range(i0 + 5, n, 5)) + [n - 1], list(range(i0 - 5, 0, -5)) + [0]):
        prec, Mp = ref, np.eye(3)
        for i in suite:
            if i in cles:
                continue
            p = pts(i)
            M, k = lier(p, ref)
            if k < 80:  # trop loin de l'ancre : on passe par l'image clé précédente
                M, k = lier(p, prec)
                exiger(k >= 40, f"caméra perdue vers l'image {i} : coupure, flou ou zoom ? Raccourcir l'extrait.")
                M = Mp @ M
            cles[i], faible, prec, Mp = M, min(faible, k), p, M
    ks = sorted(cles)
    coins = np.float32([[0, h * .3], [w, h * .3], [w, h], [0, h]])
    P = np.array([ap(cles[k], coins).ravel() for k in ks])
    P = np.stack([np.interp(range(n), ks, P[:, j]) for j in range(8)], 1)
    P = lisser(P, 1.8)
    C = [cv2.getPerspectiveTransform(coins, p.reshape(4, 2).astype(np.float32)) for p in P]
    np.savez(cache, C=np.array(C), faible=faible, cle=cle)
    return C, faible


def lisser(x, s):
    r = int(3 * s) + 1
    g = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2)
    g /= g.sum()
    r2 = min(r, len(x) - 1)
    out = np.empty_like(x)
    for j in range(x.shape[1]):
        # prolongement par symétrie centrale : pas de freinage artificiel aux extrémités
        c = np.pad(x[:, j], r2, mode="reflect", reflect_type="odd")
        c = np.pad(c, r - r2, mode="edge")
        out[:, j] = np.convolve(c, g, "valid")
    return out


# ---------------------------------------------------------------- joueurs

def taille(M, w):
    """Hauteur apparente d'un joueur (px) posé au point w du terrain.

    Le sol donne l'échelle (px par mètre) et l'angle de vue : plus on regarde de haut,
    plus un joueur debout paraît court.
    """
    w = np.asarray(w, float)
    dx, dy = ap(M, w + [.5, 0]) - ap(M, w - [.5, 0]), ap(M, w + [0, .5]) - ap(M, w - [0, .5])
    s = np.linalg.svd(np.stack([dx, dy], 2), compute_uv=False)
    plongee = np.clip(s[:, 1] / np.maximum(s[:, 0], 1e-9), 0, .9)
    return np.maximum(12, 1.85 * s[:, 0] * np.sqrt(1 - plongee ** 2))


def lab(f):
    return cv2.cvtColor(f, cv2.COLOR_BGR2LAB).astype(np.float32) * np.float32([.5, 1.3, 1.3])


def teinte_propre(f, pied, q, ref, autre):
    """Couleur du maillot d'un joueur à cet instant : lumière et distance la changent.

    Zone large, car un joueur penché n'a pas le torse au-dessus de ses pieds.
    """
    x, y = pied
    z = f[max(0, int(y - 1.05 * q)):max(1, int(y - .35 * q)), max(0, int(x - .5 * q)):max(1, int(x + .5 * q))]
    if ref is None or not z.size:
        return ref
    v = lab(z)[~((z[..., 1].astype(int) > z[..., 2] + 5) & (z[..., 1].astype(int) > z[..., 0] + 5))]
    e = np.linalg.norm(v - ref, axis=1)
    garde = e < 75
    if autre is not None:
        garde &= e < np.linalg.norm(v - autre, axis=1)
    return np.median(v[garde], 0) if garde.sum() > .02 * q * q else ref


def teintes(f, pieds, h, camp):
    """Couleur de chaque maillot, mesurée sur les joueurs pointés, et couleur du gazon."""
    L, ref = lab(f), []
    vert = (f[..., 1].astype(int) > f[..., 2] + 5) & (f[..., 1].astype(int) > f[..., 0] + 5)
    for c in (0, 1):
        s = []
        for (x, y), q, k in zip(pieds, h, camp):
            if k == c:
                b = slice(max(0, int(y - .82 * q)), max(1, int(y - .5 * q))), slice(max(0, int(x - .13 * q)), max(1, int(x + .13 * q)))
                v = L[b][~vert[b]]
                if len(v) > 5:
                    s.append(np.median(v, 0))
        ref.append(np.median(s, 0) if s else None)
    exiger(ref[0] is not None or ref[1] is not None, "aucun maillot lisible aux pieds pointés : vérifier les coordonnées")
    if ref[0] is not None and ref[1] is not None:
        e = np.linalg.norm(ref[0] - ref[1])
        exiger(e > 18, "les deux maillots ont presque la même couleur à l'image : suivi impossible")
    gz = L[vert]
    propre = [[teinte_propre(f, p, q, ref[k], ref[1 - k])] for p, q, k in zip(pieds, h, camp)]
    return ref, propre, np.median(gz[::max(1, len(gz) // 5000)], 0) if len(gz) else np.float32([50, 150, 180])


def empreinte(r):
    """Ce dont dépend le suivi : si cela change, le contrôle visuel est à refaire."""
    c = {k: r.get(k) for k in ("debut", "fin", "ancre", "terrain", "reperes", "recalages", "masques")}
    c["joueurs"] = [[j["id"], j["equipe"], j["pied"]] for j in r["joueurs"]]
    c["equipes"] = list(r["equipes"])
    return hashlib.sha256(json.dumps(c, sort_keys=True).encode()).hexdigest()


def suivre(d, r):
    n = nb_images(d)
    exiger(n > 1, "aucune image : relancer preparer")
    i0 = numero(r, r["ancre"], n)
    C, solidite = camera(d, n, i0, r.get("masques", []))
    R = np.array(r["reperes"], float)
    HW, _ = cv2.findHomography(R[:, :2], R[:, 2:], 0)
    exiger(HW is not None, "repères inutilisables : ils sont alignés")
    err = np.hypot(*(ap(HW, R[:, :2]) - R[:, 2:]).T)
    exiger(err.max() < 3, f"repère n°{int(err.argmax()) + 1} faux d'environ {err.max():.1f} m : le vérifier")
    I2W = [HW @ c for c in C]
    W2I = [np.linalg.inv(m) for m in I2W]
    J = r["joueurs"]
    m = len(J)
    noms = list(r["equipes"])
    camp = np.array([noms.index(j["equipe"]) for j in J])
    pieds = np.array([j["pied"] for j in J], float)
    w0 = ap(I2W[i0], pieds)
    X, Y = r["terrain"]
    for j, (x, y) in zip(J, w0):
        exiger(-3 < x < X + 3 and -3 < y < Y + 3, f"{j['id']} tombe hors du terrain ({x:.0f}, {y:.0f} m) : pied ou repères à revoir")
    ref, propre, gazon = teintes(charger(d, i0), pieds, taille(W2I[i0], w0), camp)

    fond = np.zeros(m, bool)

    def pas(f, i, w, dec):
        q, p = taille(W2I[i], w), ap(W2I[i], w)
        torse = p - np.stack([-dec[:, 0] * q, dec[:, 1] * q], 1)
        w2, conf = w.copy(), np.zeros(m)
        fond[:] = False
        hh, ww = f.shape[:2]
        for k in range(m):
            if ref[camp[k]] is None:
                continue
            Q, (x, y) = q[k], torse[k]
            a, b, c, e = int(max(0, x - Q)), int(min(ww, x + Q)), int(max(0, y - Q)), int(min(hh, y + Q))
            if b - a < 4 or e - c < 4:
                continue
            L = lab(f[c:e, a:b])
            dist = np.min([np.linalg.norm(L - t, axis=2) for t in [ref[camp[k]], *propre[k]]], axis=0)
            masque = (dist < 42) & (dist < .8 * np.linalg.norm(L - gazon, axis=2))
            autre = ref[1 - camp[k]]
            if autre is not None:
                masque &= dist < np.linalg.norm(L - autre, axis=2)
            o = max(2, int(.07 * Q))  # efface les lignes du terrain, plus fines qu'un torse
            masque = cv2.morphologyEx(masque.astype(np.uint8), cv2.MORPH_OPEN, np.ones((o, o), np.uint8))
            yy, xx = np.mgrid[c:e, a:b]
            fond[k] = masque.sum() > .3 * Q * Q  # bien plus qu'un torse : le décor a la couleur du maillot
            # bancs, panneaux et public ont parfois la couleur du maillot : les pieds doivent rester sur le terrain
            g = I2W[i] @ np.stack([(xx - dec[k, 0] * Q).ravel(), (yy + dec[k, 1] * Q).ravel(), np.ones(xx.size)])
            gx, gy = (g[0] / g[2]).reshape(xx.shape), (g[1] / g[2]).reshape(xx.shape)
            masque = masque * ((gx > -1) & (gx < X + 1) & (gy > -1) & (gy < Y + 1))
            for v in np.where(camp == camp[k])[0]:
                if v != k and np.hypot(*(torse[v] - torse[k])) < 1.3 * Q:
                    masque = masque * (((xx - torse[k][0]) ** 2 + (yy - torse[k][1]) ** 2) < ((xx - torse[v][0]) ** 2 + (yy - torse[v][1]) ** 2))
            for _ in range(5):
                g = masque * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * (.24 * Q) ** 2))
                s = g.sum()
                conf[k] = s / Q ** 2
                if conf[k] < CONF_MIN:
                    break
                x, y = (g * xx).sum() / s, (g * yy).sum() / s
            if conf[k] >= CONF_MIN:
                w2[k] = ap(I2W[i], [[x - dec[k, 0] * Q, y + dec[k, 1] * Q]])[0]
        return w2, conf

    # écart torse -> pied propre à chaque joueur, mesuré sur l'image d'ancrage
    dec = np.tile([0., .66], (m, 1))
    f0 = charger(d, i0)
    for _ in range(5):
        w, c0 = pas(f0, i0, w0, dec)
        e = ap(W2I[i0], w) - pieds
        q = taille(W2I[i0], w0)
        dec[:, 0] += e[:, 0] / q
        dec[:, 1] = np.clip(dec[:, 1] - e[:, 1] / q, .3, .85)
    dec[:, 0] *= .25
    ids = [j["id"] for j in J]
    rec = {}
    for c in r.get("recalages", []):
        rec.setdefault(numero(r, c["t"], n), []).append((ids.index(c["id"]), c["pied"]))
    T, F, A = np.zeros((n, m, 2)), np.zeros((n, m)), np.zeros((n, m), bool)
    T[i0], F[i0] = w0, np.maximum(c0, CONF_MIN)
    lim = VITESSE_MAX / FPS
    sauts = []
    for sens in (range(i0 + 1, n), range(i0 - 1, -1, -1)):
        w, v = w0.copy(), np.zeros((m, 2))
        dernier = np.full(m, i0)
        for i in sens:
            nw, c = pas(charger(d, i), i, w + v, dec)
            dv, ok = nw - w, c >= CONF_MIN
            s = np.hypot(*dv.T)
            dv[s > lim] *= (lim / s[s > lim])[:, None]
            v = np.where(ok[:, None], .72 * v + .28 * dv, .88 * v)
            w = w + np.where(ok[:, None], dv, v)
            for k, p in rec.get(i, []):
                vrai = ap(I2W[i], [p])[0]
                delta = vrai - w[k]
                # l'écart est réparti depuis le point sûr précédent, sans saut à l'image
                pas_ = 1 if i > i0 else -1
                N = abs(i - dernier[k])
                for u, z in enumerate(range(dernier[k] + pas_, i, pas_), 1):
                    T[z, k] += delta * u / N
                    F[z, k] = max(F[z, k], CONF_MIN)
                w[k], v[k], c[k], dernier[k] = vrai, 0, CONF_MIN, i
                propre[k].append(teinte_propre(charger(d, i), p, taille(W2I[i], vrai[None])[0], ref[camp[k]], ref[1 - camp[k]]))
            T[i], F[i], A[i] = w, c, fond
    T = np.stack([lisser(T[:, k], 3.) for k in range(m)], 1)
    alertes = []
    dehors = (T[..., 0] < -1.5) | (T[..., 0] > X + 1.5) | (T[..., 1] < -1.5) | (T[..., 1] > Y + 1.5)
    F[dehors] = 0
    for k in range(m):
        i = 0
        while i < n:
            if F[i, k] < CONF_MIN:
                e = i
                while e < n and F[e, k] < CONF_MIN:
                    e += 1
                if e - i >= .3 * FPS:
                    alertes.append((ids[k], r["debut"] + i / FPS, r["debut"] + (e - 1) / FPS))
                i = e
            else:
                i += 1
        for z in range(k):
            pr = (np.hypot(*(T[:, k] - T[:, z]).T) < .6) & (camp[k] == camp[z])
            if pr.sum() >= .3 * FPS:
                sauts.append((ids[z], ids[k], r["debut"] + int(np.argmax(pr)) / FPS))
    np.savez(Path(d) / "suivi.npz", T=T, F=F, W2I=np.array(W2I), ids=ids, camp=camp, empreinte=empreinte(r))
    return dict(T=T, F=F, W2I=W2I, ids=ids, camp=camp, n=n, solidite=solidite, err=err, alertes=alertes, confus=sauts, decor=[(ids[k], A[:, k].mean()) for k in range(m) if A[:, k].mean() > .25])


def cmd_suivre(a):
    d = Path(a.dossier)
    r = lire_reglage(d)
    valider(r)
    s = suivre(d, r)
    coul = [COULEURS[e["trace"]] for e in r["equipes"].values()]
    tuiles, X, Y = [], *r["terrain"]
    for i in np.linspace(0, s["n"] - 1, 8).astype(int):
        im = Image.fromarray(charger(d, i)[..., ::-1])
        g = ImageDraw.Draw(im)
        M = s["W2I"][i]
        p, q = ap(M, s["T"][i]), taille(M, s["T"][i])
        for k, (x, y) in enumerate(p):
            g.ellipse((x - .4 * q[k], y - .15 * q[k], x + .4 * q[k], y + .15 * q[k]), outline=coul[s["camp"][k]], width=4)
            g.text((x + .45 * q[k], y - 8), s["ids"][k] + ("?" if s["F"][i, k] < CONF_MIN else ""), font=police("Bold", 26), fill=(255, 255, 0), stroke_width=3, stroke_fill=(0, 0, 0))
        g.line([tuple(v) for v in ap(M, [(X / 2, v) for v in np.linspace(0, Y, 9)])], fill=(255, 0, 255), width=3)
        haut = int(np.clip(p[:, 1].min() - 90, 0, im.height - 200))
        bas = int(np.clip(p[:, 1].max() + 60, haut + 200, im.height))
        im = im.crop((0, haut, im.width, bas)).resize((1280, int((bas - haut) * 1280 / im.width)))
        ImageDraw.Draw(im).text((10, 8), hms(r["debut"] + i / FPS), font=police("Bold", 30), fill=BLANC, stroke_width=3, stroke_fill=(0, 0, 0))
        tuiles.append(im)
    P = Image.new("RGB", (2560, sum(max(tuiles[k].height, tuiles[k + 1].height) for k in range(0, 8, 2))))
    y = 0
    for k in range(0, 8, 2):
        P.paste(tuiles[k], (0, y))
        P.paste(tuiles[k + 1], (1280, y))
        y += max(tuiles[k].height, tuiles[k + 1].height)
    P.save(d / "controle.jpg", quality=90)
    print(f"Repères : écart moyen {s['err'].mean():.2f} m, maximum {s['err'].max():.2f} m. Caméra : {s['solidite']} points fixes au moins.")
    for i, x, y in s["alertes"]:
        print(f"PERDU : {i} de {hms(x)} à {hms(y)}. Ajouter un recalage dans cet intervalle.")
    for i, j, t in s["confus"]:
        print(f"CONFUSION possible : {i} et {j} superposés vers {hms(t)}.")
    if s["decor"]:
        print("DÉCOR de la couleur du maillot autour de " + ", ".join(f"{i} ({100 * q:.0f} % du temps)" for i, q in s["decor"]) +
              " : ces anneaux peuvent glisser sans être signalés perdus. Les vérifier de près.")
    print(f"Regarder {d}/controle.jpg : la ligne magenta doit couvrir la ligne médiane, chaque anneau être aux pieds du bon joueur.")
    if not s["alertes"] and not s["confus"]:
        print("Aucune perte signalée. Cela ne prouve pas que chaque anneau est sur le bon joueur.")


# ---------------------------------------------------------------- rendu

def police(style, n):
    for f in (f"/usr/share/fonts/opentype/inter/Inter-{style}.otf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, n)
    return ImageFont.load_default(n)


def doux(x):
    x = min(1., max(0., x))
    return x * x * (3 - 2 * x)


def ajuster(d, texte, style, n, largeur):
    while n > 14 and d.textlength(texte, font=police(style, n)) > largeur:
        n -= 1
    return police(style, n)


class Rendu:
    def __init__(self, dossier, r, p):
        z = np.load(Path(dossier) / "suivi.npz")
        self.d, self.r, self.p = dossier, r, p
        self.T, self.W2I, self.ids, self.camp = z["T"], z["W2I"], list(z["ids"]), z["camp"]
        self.nom = {j["id"]: j.get("nom", "") for j in r["joueurs"]}
        self.coul = [COULEURS[e["trace"]] for e in r["equipes"].values()]
        n = len(self.T)
        self.a, self.b = numero(r, p.get("debut", r["debut"]), n), numero(r, p.get("fin", r["fin"]), n)
        self.vh = H - BANDE

    def liste(self):
        """Images à montrer : (numéro, secondes écoulées), avec ralenti et arrêts."""
        out, arrets = [], {numero(self.r, x["t"], len(self.T)): float(x.get("duree", 3)) for x in self.p.get("arrets", [])}
        x, fait = float(self.a), set()
        while x <= self.b:
            i = int(x)
            for k in sorted(arrets):
                if k <= i and k not in fait:
                    fait.add(k)
                    out += [k] * int(arrets[k] * FPS)
            out.append(i)
            x += self.p.get("vitesse", 1)
        return out

    def k(self, i):
        return self.ids.index(i)

    def image(self, i, t):
        r, vh = self.r, self.vh
        f = charger(self.d, i)
        fh, fw = f.shape[:2]
        zoom = next((e for e in self.p["effets"] if e["type"] == "zoom"), None)
        larg = min(fw, fh * W / vh)
        x0, y0 = (fw - larg) / 2, max(0, (fh - larg * vh / W))  # sans zoom, on garde le bas : le terrain
        if zoom:
            c = ap(self.W2I[i], self.T[i, [self.k(v) for v in zoom["joueurs"]]]).mean(0)
            u = doux(t / 1.6)
            l2 = larg / float(zoom.get("facteur", 2.2))
            l1 = larg + (l2 - larg) * u
            cx, cy = x0 + larg / 2, y0 + larg * vh / W / 2
            cx, cy = cx + (c[0] - cx) * u, cy + (c[1] - .06 * fh - cy) * u
            larg = l1
            x0 = np.clip(cx - larg / 2, 0, fw - larg)
            y0 = np.clip(cy - larg * vh / W / 2, 0, max(0, fh - larg * vh / W))
        s = W / larg
        im = cv2.warpAffine(f, np.float64([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, vh), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)[..., ::-1].copy()
        V = np.array([[s, 0, -x0 * s], [0, s, -y0 * s], [0, 0, 1]]) @ self.W2I[i]
        pos, q = ap(V, self.T[i]), taille(V, self.T[i])
        R, G, B = (im[..., j].astype(np.int16) for j in range(3))
        devant = (~((G > R + 5) & (G > B + 5))).astype(np.uint8)
        devant = cv2.GaussianBlur(cv2.morphologyEx(devant, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(np.float32), (3, 3), 0)
        al, SS = doux(t / .45), 2
        sol = Image.new("RGBA", (W * SS, vh * SS))
        d = ImageDraw.Draw(sol)
        tags, mesure, phares = {}, None, []
        X, Y = r["terrain"]

        def anneau(k, c, plein=90):
            x, y = pos[k] * SS
            rx, ry = .45 * q[k] * SS, .165 * q[k] * SS
            d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=c + (int(plein * al),), outline=c + (int(255 * al),), width=7)

        def surface(pts, c, plein, bord):
            pts = np.asarray(pts, float)
            z = np.concatenate([np.linspace(pts[j], pts[(j + 1) % len(pts)], 12, endpoint=False) for j in range(len(pts))])
            # un point derrière la caméra se projette n'importe où : on l'écarte
            w = np.c_[z, np.ones(len(z))] @ V[2]
            w0 = np.append(self.T[i].mean(0), 1) @ V[2]
            z = [tuple(v) for v in ap(V, z[w * np.sign(w0) > .05 * abs(w0)]) * SS]
            if len(z) > 2:
                d.polygon(z, fill=c + (int(plein * al),))
                d.line(z + [z[0]], fill=c + (int(bord * al),), width=6)

        def etiquette(k, c):
            if self.nom[self.ids[k]]:
                tags[k] = c

        for e in self.p["effets"]:
            ks = [self.k(v) for v in e.get("joueurs", [])]
            cj = lambda k: COULEURS.get(e.get("couleur"), self.coul[self.camp[k]])
            if e["type"] == "demi_espaces":
                bas, pt = Y / 2 - 20.16, Y / 2 - 9.16
                for y in (bas, Y - pt):
                    surface([[0, y], [X, y], [X, y + 11], [0, y + 11]], COULEURS.get(e.get("couleur"), JAUNE), 80, 200)
            elif e["type"] == "zone":
                surface(e["points"], COULEURS.get(e.get("couleur"), JAUNE), 80, 200)
            elif e["type"] == "bloc":
                c = list(r["equipes"]).index(e["equipe"])
                v = np.where(self.camp == c)[0]
                surface(cv2.convexHull(self.T[i, v].astype(np.float32))[:, 0], self.coul[c], 75, 235)
                for k in v:
                    anneau(k, self.coul[c], 60)
                if e.get("mesures", True):
                    m = np.ptp(self.T[max(0, i - 5):i + 6][:, v], axis=1).mean(0)
                    mesure = f"{r['equipes'][e['equipe']]['nom']} : environ {round(m[0])} m de long, {round(m[1])} m de large ({len(v)} joueurs suivis)"
            elif e["type"] == "relier":
                o = ks if e.get("ordre") == "donne" else sorted(ks, key=lambda k: self.T[i, k, 1])
                d.line([tuple(pos[k] * SS) for k in o], fill=cj(ks[0]) + (int(235 * al),), width=9, joint="curve")
                for k in ks:
                    anneau(k, cj(k))
                    etiquette(k, cj(k))
            elif e["type"] == "trace":
                for k in ks:
                    z = ap(V, self.T[self.a:i + 1, k]) * SS
                    for j in range(1, len(z)):
                        u = j / len(z)
                        d.line((*z[j - 1], *z[j]), fill=cj(k) + (int(90 + 165 * u),), width=int(6 + 9 * u))
                    anneau(k, cj(k))
                    etiquette(k, cj(k))
            elif e["type"] == "fleche":
                a, b = (pos[self.k(v)] if isinstance(v, str) else ap(V, [v])[0] for v in (e["de"], e["vers"]))
                c, a, b = COULEURS.get(e.get("couleur"), JAUNE), a * SS, b * SS
                L = np.hypot(*(b - a))
                if L > 60:
                    u = (b - a) / L
                    a, b = a + u * 24, a + (b - a - u * 24) * max(.05, al)
                    v = np.array([-u[1], u[0]])
                    d.line((*a, *(b - u * 20)), fill=c + (255,), width=11)
                    d.polygon([tuple(b), tuple(b - u * 38 + v * 17), tuple(b - u * 38 - v * 17)], fill=c + (255,))
            else:  # anneau, phare, zoom
                for k in ks:
                    c = COULEURS.get(e.get("couleur"), JAUNE) if e["type"] == "phare" else cj(k)
                    if e["type"] != "zoom" or e.get("anneaux", True):
                        anneau(k, c, 110 if e["type"] == "phare" else 90)
                        etiquette(k, c)
                    if e["type"] == "phare":
                        phares.append(k)
        if phares:
            spot, cone = np.zeros((vh, W), np.float32), np.zeros((vh, W), np.float32)
            for k in phares:
                (x, y), h = pos[k], q[k]
                if not (-W < x < 2 * W and -vh < y < 2 * vh):
                    continue
                cv2.ellipse(spot, (int(x), int(y)), (int(.62 * h), int(.24 * h)), 0, 0, 360, 1, -1)
                cv2.ellipse(spot, (int(x), int(y - .5 * h)), (int(.36 * h), int(.62 * h)), 0, 0, 360, 1, -1)
                cv2.fillPoly(cone, [np.int32([[x - .62 * h, y], [x + .62 * h, y], [x + .2 * h + 60, -10], [x - .2 * h + 60, -10]])], 1.)
            spot = cv2.GaussianBlur(spot, (0, 0), 5)[..., None]
            lum = np.maximum(spot, cv2.GaussianBlur(cone, (0, 0), 7)[..., None] * .7)
            base, pres = im.astype(np.float32), np.clip(spot * 1.3, 0, 1) * al
            im = np.clip(base * (1 - .62 * al) * (1 - pres) + base * pres * 1.06 + np.array([255, 244, 205]) * lum * (.24 - .14 * spot) * al, 0, 255)
        ov = np.array(sol.resize((W, vh), Image.BILINEAR)).astype(np.float32)
        aa = ov[..., 3:] / 255 * (1 - devant[..., None])
        im = Image.fromarray((im * (1 - aa) + ov[..., :3] * aa).astype(np.uint8)).convert("RGBA")
        O = Image.new("RGBA", (W, vh))
        d = ImageDraw.Draw(O)
        if al > .5:
            ft = police("Bold", 22)
            for k, c in tags.items():
                x, y = pos[k][0], pos[k][1] - 1.18 * q[k] - 18
                if 0 < x < W:
                    l = d.textlength(self.nom[self.ids[k]], font=ft)
                    d.rounded_rectangle((x - l / 2 - 9, y - 15, x + l / 2 + 9, y + 15), 8, fill=c + (255,))
                    d.text((x, y), self.nom[self.ids[k]], font=ft, fill=ENCRE, anchor="mm")
        texte = mesure or self.p.get("texte", "")
        haut = 158 if texte else 92
        o = vh - haut - 30 if self.p.get("panneau") == "bas" else 54
        d.rounded_rectangle((30, o, 830, o + haut), 14, fill=ENCRE + (228,))
        d.rectangle((30, o + 14, 38, o + haut - 14), fill=JAUNE)
        d.text((58, o + 46), self.p["titre"], font=ajuster(d, self.p["titre"], "ExtraBold", 38, 750), fill=BLANC, anchor="lm")
        if texte:
            d.text((58, o + 114), texte, font=ajuster(d, texte, "SemiBold", 26, 750), fill=(232, 238, 242), anchor="lm")
        im.alpha_composite(O)
        cv = Image.new("RGB", (W, H), ENCRE)
        cv.paste(im.convert("RGB"), (0, 0))
        d, x, fs = ImageDraw.Draw(cv), 30, police("SemiBold", 19)
        for e, c in zip(r["equipes"].values(), self.coul):
            d.ellipse((x, vh + 13, x + 14, vh + 27), fill=c)
            d.text((x + 22, vh + 20), e["nom"], font=fs, fill=BLANC, anchor="lm")
            x += 50 + int(d.textlength(e["nom"], font=fs))
        d.text((W - 30, vh + 20), r.get("mention", "Lecture proposée, non validée par l'entraîneur. Positions et distances approximatives."),
               font=fs, fill=(190, 200, 208), anchor="rm")
        return cv


def rendre_passage(x):
    dossier, r, p, sortie = x
    cv2.setNumThreads(1)
    v = Rendu(dossier, r, p)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", "1", str(sortie)], stdin=subprocess.PIPE)
    ordre = v.liste()
    for j, i in enumerate(ordre):
        ff.stdin.write(v.image(i, j / FPS).tobytes())
    ff.stdin.close()
    exiger(ff.wait() == 0, f"encodage impossible : {p['titre']}")
    return len(ordre) / FPS


def cmd_rendre(a):
    d, s = Path(a.dossier), Path(a.sortie)
    r = lire_reglage(d)
    valider(r, effets=True)
    exiger((d / "suivi.npz").exists(), "lancer d'abord suivre")
    exiger(str(np.load(d / "suivi.npz")["empreinte"]) == empreinte(r),
           "le réglage a changé depuis le suivi : relancer suivre, puis regarder controle.jpg")
    if a.apercu:
        for n, p in enumerate(r["passages"], 1):
            v = Rendu(d, r, p)
            v.image((v.a + v.b) // 2, 9).save(d / f"apercu-{n}.jpg", quality=88)
            print(d / f"apercu-{n}.jpg")
        return
    exiger(a.controle_fait, "regarder controle.jpg, corriger les recalages, puis relancer avec --controle-fait")
    exiger(s.suffix == ".mp4", "la sortie doit être un .mp4")
    exiger(not s.exists(), f"{s} existe déjà")
    tmp = d / "passages"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    s.parent.mkdir(parents=True, exist_ok=True)
    taches = [(d, r, p, tmp / f"{n:02d}.mp4") for n, p in enumerate(r["passages"])]
    with ProcessPoolExecutor(min(len(taches), os.cpu_count() or 1), mp_context=multiprocessing.get_context("spawn")) as ex:
        durees = list(ex.map(rendre_passage, taches))
    (tmp / "liste.txt").write_text("".join(f"file '{t[3].name}'\n" for t in taches), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "liste.txt"), "-c", "copy", "-movflags", "+faststart", str(s)], check=True)
    t = 0.
    for p, x in zip(r["passages"], durees):
        print(f"{hms(t)}  {p['titre']}")
        t += x
    print(f"{s} : {t:.1f} s")


def main(argv=None):
    ap_ = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap_.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("preparer"); p.add_argument("video"); p.add_argument("dossier")
    for o in ("--debut", "--fin", "--ancre"):
        p.add_argument(o, required=True)
    p = sp.add_parser("image"); p.add_argument("dossier"); p.add_argument("--t", required=True); p.add_argument("--zone"); p.add_argument("--sortie")
    p = sp.add_parser("suivre"); p.add_argument("dossier")
    p = sp.add_parser("rendre"); p.add_argument("dossier"); p.add_argument("sortie", nargs="?", default="habillage.mp4")
    p.add_argument("--controle-fait", action="store_true"); p.add_argument("--apercu", action="store_true", help="une image par passage, sans vidéo")
    a = ap_.parse_args(argv)
    try:
        globals()["cmd_" + a.cmd](a)
    except (Erreur, KeyError) as e:
        print("ERREUR :", f"champ manquant dans reglage.json : {e}" if isinstance(e, KeyError) else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
