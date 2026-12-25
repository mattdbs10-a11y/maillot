#!/usr/bin/env python3
"""Outil commun des agents PEP. Aucune dépendance Python ; ffmpeg/ffprobe requis pour la vidéo.

Principe : tout ce qui doit être exact (temps, comptages, références) est calculé
ici, jamais estimé par un agent.
"""
import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHAMPS = ["id", "debut", "fin", "equipe", "joueurs", "phase", "code", "realise", "comportement", "principe",
          "zone", "fait", "interpretation", "visibilite", "decision", "resultat",
          "statut", "valide_par"]
PHASES = {"org_off", "org_def", "trans_off", "trans_def", "cpa_off", "cpa_def"}
VALEURS = {
    "equipe": {"nous", "adverse"},
    "realise": {"oui", "non", "non_visible"},
    "phase": PHASES,
    "visibilite": {"complete", "partielle", "insuffisante"},
    "decision": {"adaptee", "discutable", "inadaptee", "non_jugeable", ""},
    "resultat": {"reussi", "echoue", "neutre", "non_visible", ""},
    "statut": {"hypothese", "valide", "rejete"},
}
POLICES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"]


COUVERTURE = ["code", "equipe", "debut", "fin"]
GPS = ["joueur", "date", "seance", "metrique", "valeur", "unite", "seuil", "appareil", "duree_min"]


class Erreur(Exception):
    pass


def dictionnaire():
    """Dictionnaire commun, complété ou remplacé par la version privée de l'entraîneur."""
    d = {}
    for f in (RACINE / "modeles" / "dictionnaire.csv", RACINE / "prive" / "referentiel" / "dictionnaire.csv"):
        if f.is_file():
            for l in lire_csv(f, ["code", "phase", "libelle", "opportunite", "critere", "contre_exemple"]):
                if set(l["phase"].split("|")) - PHASES:
                    raise Erreur(f"{f.name} : phase inconnue pour {l['code']}")
                d[l["code"]] = l
    return d


def secondes(texte):
    """Accepte 75, 75.5, 1:15, 01:01:15."""
    if not re.fullmatch(r"\d+(\.\d+)?|\d+:[0-5]\d(:[0-5]\d)?(\.\d+)?", str(texte).strip()):
        raise Erreur(f"horodatage illisible : {texte!r} (attendu mm:ss ou hh:mm:ss)")
    total = 0.0
    for part in str(texte).strip().split(":"):
        total = total * 60 + float(part)
    return total


def horodatage(s):
    s = int(s)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def lancer(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        raise Erreur(f"{cmd[0]} a échoué : {r.stderr.strip()[-600:]}")
    return r.stdout


def infos_video(video):
    if not Path(video).is_file():
        raise Erreur(f"vidéo introuvable : {video}")
    d = json.loads(lancer(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                           "-of", "json", video]))
    flux = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not flux:
        raise Erreur("aucune piste vidéo dans ce fichier")
    n, q = map(int, flux["avg_frame_rate"].split("/"))
    return {"duree_s": round(float(d["format"]["duration"]), 2),
            "duree": horodatage(float(d["format"]["duration"])),
            "largeur": flux["width"], "hauteur": flux["height"],
            "images_par_s": round(n / q, 2) if q else None}


def lire_csv(f, champs):
    if not Path(f).is_file():
        raise Erreur(f"fichier absent : {f}")
    with Path(f).open(encoding="utf-8-sig", newline="") as h:
        r = csv.DictReader(h)
        manquants = [c for c in champs if c not in (r.fieldnames or [])]
        if manquants:
            raise Erreur(f"{Path(f).name}, colonnes manquantes : " + ", ".join(manquants))
        lignes = []
        for n, ligne in enumerate(r, 2):
            if None in ligne or None in ligne.values():
                raise Erreur(f"{Path(f).name} ligne {n} : nombre de colonnes incorrect "
                             "(texte avec virgule sans guillemets ?)")
            lignes.append({k: v.strip() for k, v in ligne.items()})
        return lignes


def lire(dossier):
    return lire_csv(Path(dossier) / "observations.csv", CHAMPS)


def couverture(dossier):
    """Intervalles où TOUTES les opportunités d'un code ont été relevées (seule base d'un ratio)."""
    f = Path(dossier) / "couverture.csv"
    if not f.is_file():
        return []
    dico, res = dictionnaire(), []
    for l in lire_csv(f, COUVERTURE):
        a, b = secondes(l["debut"]), secondes(l["fin"])
        if l["code"] not in dico or l["equipe"] not in VALEURS["equipe"] or b <= a:
            raise Erreur(f"couverture.csv : ligne invalide {l}")
        res.append((l["code"], l["equipe"], a, b))
    return res


def controler(lignes, duree=None):
    pb, vus, dico = [], set(), dictionnaire()
    for o in lignes:
        i = o["id"] or "(sans id)"
        if not re.fullmatch(r"O\d+", o["id"]):
            pb.append(f"{i} : identifiant attendu O1, O2, ...")
        if o["id"] in vus:
            pb.append(f"{i} : identifiant en double")
        vus.add(o["id"])
        for champ, permis in VALEURS.items():
            if o[champ] not in permis:
                pb.append(f"{i} : {champ}={o[champ]!r}, attendu {sorted(v for v in permis if v)}")
        if not o["fait"]:
            pb.append(f"{i} : fait vide")
        if o["code"] == "LIBRE":
            if not o["comportement"]:
                pb.append(f"{i} : code LIBRE sans étiquette dans comportement")
        elif o["code"] not in dico:
            pb.append(f"{i} : code {o['code']!r} absent du dictionnaire (sinon LIBRE)")
        elif o["phase"] in PHASES and o["phase"] not in dico[o["code"]]["phase"].split("|"):
            pb.append(f"{i} : {o['code']} relève de {dico[o['code']]['phase']}, pas de {o['phase']}")
        if o["visibilite"] == "insuffisante" and o["realise"] in ("oui", "non"):
            pb.append(f"{i} : realise={o['realise']} alors que la visibilité est insuffisante")
        try:
            a, b = secondes(o["debut"]), secondes(o["fin"])
            if b <= a:
                pb.append(f"{i} : fin avant ou égale au début")
            if duree is not None and b > duree + 1:
                pb.append(f"{i} : {o['fin']} dépasse la vidéo ({horodatage(duree)})")
        except Erreur as e:
            pb.append(f"{i} : {e}")
        if o["statut"] == "valide" and not o["valide_par"]:
            pb.append(f"{i} : statut 'valide' sans nom d'entraîneur dans valide_par")
        if o["visibilite"] == "insuffisante" and o["interpretation"]:
            pb.append(f"{i} : interprétation donnée alors que la visibilité est insuffisante")
        if o["visibilite"] == "insuffisante" and o["decision"] not in ("", "non_jugeable"):
            pb.append(f"{i} : décision jugée alors que la visibilité est insuffisante")
    return pb


def exploitables(lignes):
    return [o for o in lignes if o["statut"] != "rejete" and o["realise"] != "non_visible"
            and o["visibilite"] != "insuffisante"]


def observations_sures(dossier, duree=None):
    lignes = lire(dossier)
    pb = controler(lignes, duree)
    if pb:
        raise Erreur("observations invalides :\n- " + "\n- ".join(pb))
    return lignes


def cmd_diagnostic(a):
    ok = True
    print(f"Python {sys.version.split()[0]} : {'OK' if sys.version_info >= (3, 11) else 'trop ancien (3.11 requis)'}")
    ok &= sys.version_info >= (3, 11)
    for outil in ("ffmpeg", "ffprobe"):
        present = shutil.which(outil)
        print(f"{outil} : {present or 'ABSENT'}")
        ok &= bool(present)
    if shutil.which("ffmpeg"):
        filtres = lancer(["ffmpeg", "-hide_banner", "-filters"])
        manque = [f for f in ("drawtext", "tile", "select") if not re.search(rf"\s{f}\s", filtres)]
        print("filtres ffmpeg : " + ("OK" if not manque else "MANQUANTS : " + ", ".join(manque)))
        ok &= not manque
    print(f"dictionnaire : {len(dictionnaire())} codes")
    for f in ("modele-de-jeu.md", "fiabilite.md"):
        print(f"prive/referentiel/{f} : {'présent' if (RACINE / 'prive/referentiel' / f).is_file() else 'absent'}")
    if not ok:
        raise Erreur("installation incomplète")


# --- commandes ---------------------------------------------------------------

def cmd_infos(a):
    print(json.dumps(infos_video(a.video), indent=2, ensure_ascii=False))


def cmd_planche(a):
    """Mosaïque d'images horodatées : c'est ainsi que les agents « voient » la vidéo."""
    duree = infos_video(a.video)["duree_s"]
    debut = secondes(a.debut)
    fin = min(secondes(a.fin) if a.fin else duree, duree)
    if debut >= fin:
        raise Erreur(f"intervalle vide (durée de la vidéo : {horodatage(duree)})")
    if a.pas <= 0 or a.colonnes < 1 or a.lignes < 1:
        raise Erreur("pas, colonnes et lignes doivent être positifs")
    par_planche = a.colonnes * a.lignes
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    temps, t = [], debut
    while t < fin - 0.05:
        temps.append(t)
        t += a.pas
    if len(temps) > a.max_images:
        raise Erreur(f"{len(temps)} images demandées (max {a.max_images}) : réduis l'intervalle ou augmente --pas")
    police = next((f"fontfile={f}:" for f in POLICES if Path(f).exists()), "")
    for n in range(0, len(temps), par_planche):
        lot = temps[n:n + par_planche]
        t0 = lot[0]
        base = "%{pts\\:hms\\:" + f"{t0:.3f}" + "}"
        rangs = -(-len(lot) // a.colonnes)
        # Le temps incrusté est celui de l'image réellement sélectionnée (pas de resynchronisation fps).
        filtre = (f"select='isnan(prev_selected_t)+gte(t-prev_selected_t,{a.pas - 0.01:.3f})',"
                  f"scale={a.largeur}:-2,"
                  f"drawtext={police}text='{base}':x=8:y=8:fontsize={max(14, a.largeur // 28)}:"
                  "fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=5,"
                  f"tile={a.colonnes}x{rangs}:nb_frames={len(lot)}:padding=4")
        nom = sortie / f"planche_{horodatage(t0).replace(':', '-')}_{int(t0 % 1 * 1000):03d}.jpg"
        lancer(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{len(lot) * a.pas:.3f}",
                "-i", a.video, "-vf", filtre, "-frames:v", "1", "-q:v", "3", nom])
        print(nom)


def cmd_nouveau(a):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.nom):
        raise Erreur("nom attendu en minuscules, chiffres et tirets : 2027-01-16-adversaire")
    d = RACINE / "prive" / "matchs" / a.nom
    if d.exists():
        raise Erreur(f"existe déjà : {d}")
    d.mkdir(parents=True)
    shutil.copy(RACINE / "modeles" / "fiche-match.md", d / "fiche.md")
    with (d / "observations.csv").open("w", encoding="utf-8", newline="") as h:
        csv.writer(h).writerow(CHAMPS)
    with (d / "couverture.csv").open("w", encoding="utf-8", newline="") as h:
        csv.writer(h).writerow(COUVERTURE)
    print(d)


def cmd_verifier(a):
    lignes = lire(a.dossier)
    duree = infos_video(a.video)["duree_s"] if a.video else None
    pb = controler(lignes, duree)
    if pb:
        raise Erreur("\n- ".join(["observations invalides :"] + pb))
    print(f"OK : {len(lignes)} observations, dont {len(exploitables(lignes))} exploitables"
          + ("" if a.video else " (bornes non vérifiées : pas de --video)"))


def etiquette(o, dico):
    return f"LIBRE : {o['comportement']}" if o["code"] == "LIBRE" else f"{o['code']} {dico[o['code']]['libelle']}"


def cmd_compter(a):
    """« X réalisés sur N opportunités » seulement là où toutes les opportunités ont été relevées."""
    dico, groupes, total = dictionnaire(), defaultdict(list), 0
    for d in a.dossiers:
        zones = couverture(d)
        for o in observations_sures(d):
            if o["statut"] == "rejete":
                continue
            total += 1
            x = secondes(o["debut"])
            couvert = any(c == o["code"] and e == o["equipe"] and t0 <= x <= t1 for c, e, t0, t1 in zones)
            groupes[(o["equipe"], etiquette(o, dico))].append((Path(d).name, o, couvert))
    print(f"{total} observations non rejetées, {len(a.dossiers)} match(s). « Sur opportunités » : uniquement "
          "dans les intervalles déclarés dans couverture.csv. Ailleurs, un nombre d'occurrences n'est pas une fréquence.\n")
    print("| Équipe | Comportement | Réalisés vus | Sur opportunités (couvert) | Non visibles | Matchs | "
          "Validées | Décisions adaptées / jugées | Références (réalisés ; non réalisés) |")
    print("|---|---|---|---|---|---|---|---|---|")
    for (e, c), v in sorted(groupes.items(), key=lambda x: (-len(x[1]), x[0])):
        vus = [(m, o, k) for m, o, k in v if o in exploitables([o])]
        oui = [(m, o) for m, o, _ in vus if o["realise"] == "oui"]
        non = [(m, o) for m, o, _ in vus if o["realise"] == "non"]
        cz = [o for _, o, k in vus if k]
        ratio = f"{sum(o['realise'] == 'oui' for o in cz)} / {len(cz)}" if cz else "non mesurable"
        jugees = [o for _, o, _ in vus if o["decision"] not in ("", "non_jugeable")]

        def refs(z):
            return ", ".join(f"{m}:{o['id']}" if len(a.dossiers) > 1 else o["id"] for m, o in z) or "-"
        print(f"| {e} | {c} | {len(oui)} | {ratio} | {len(v) - len(vus)} | {len({m for m, _, _ in v})} | "
              f"{sum(o['statut'] == 'valide' for _, o, _ in v)} | "
              f"{sum(o['decision'] == 'adaptee' for o in jugees)} / {len(jugees)} | {refs(oui)} ; {refs(non)} |")


def cmd_valider(a):
    """Inscrit la décision de l'entraîneur ; à lancer seulement après son accord sur ces observations."""
    if not a.par.strip():
        raise Erreur("--par : nom de l'entraîneur obligatoire")
    lignes = observations_sures(a.dossier)
    voulus = set(a.ids.split(","))
    absents = voulus - {o["id"] for o in lignes}
    if absents:
        raise Erreur("observations absentes : " + ", ".join(sorted(absents)))
    for o in lignes:
        if o["id"] in voulus:
            o["statut"], o["valide_par"] = ("rejete" if a.rejeter else "valide"), a.par.strip()
    f = Path(a.dossier) / "observations.csv"
    tmp = f.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    tmp.replace(f)
    print(f"{len(voulus)} observation(s) : {'rejetée(s)' if a.rejeter else 'validée(s)'} par {a.par.strip()}")


def mediane(v):
    v, n = sorted(v), len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def cmd_gps(a):
    """Résume des mesures GPS sans jamais mélanger deux définitions."""
    groupes, refus = defaultdict(list), []
    for n, l in enumerate(lire_csv(a.fichier, GPS), 2):
        manque = [c for c in ("joueur", "metrique", "unite", "appareil") if not l[c]]
        if re.search(r"sprint|haute|intens|hsr|accel|accél|décél|decel", l["metrique"], re.I) and not l["seuil"]:
            manque.append("seuil")
        if manque:
            refus.append(f"ligne {n} : {', '.join(manque)} inconnu(e)")
        elif not l["valeur"]:
            refus.append(f"ligne {n} : valeur absente (inconnue, pas zéro)")
        else:
            if not re.fullmatch(r"-?\d+([.,]\d+)?", l["valeur"]):
                raise Erreur(f"ligne {n} : valeur illisible {l['valeur']!r}")
            groupes[(l["metrique"], l["unite"], l["seuil"] or "sans objet", l["appareil"])].append(
                (float(l["valeur"].replace(",", ".")), l))
    print("| Métrique | Unité | Seuil | Appareil | Mesures | Joueurs | Min | Médiane | Max | Durée renseignée |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for (m, u, se, ap), v in sorted(groupes.items()):
        x = [i for i, _ in v]
        print(f"| {m} | {u} | {se} | {ap} | {len(v)} | {len({l['joueur'] for _, l in v})} | {min(x):g} | "
              f"{mediane(x):g} | {max(x):g} | {sum(bool(l['duree_min']) for _, l in v)} / {len(v)} |")
    par_metrique = defaultdict(int)
    for k in groupes:
        par_metrique[k[0]] += 1
    for m in sorted(k for k, n in par_metrique.items() if n > 1):
        print(f"\nATTENTION : « {m} » a {par_metrique[m]} définitions différentes. Ne pas comparer ni additionner.")
    if refus:
        print("\nExclues du calcul :\n- " + "\n- ".join(refus))


def cmd_fiabilite(a):
    """Compare le codage d'un agent à un codage humain de référence sur les mêmes intervalles."""
    ref = [o for o in observations_sures(a.reference) if o["realise"] == "oui"]
    test = [o for o in observations_sures(a.agent) if o["realise"] == "oui"]
    paires = sorted((abs(secondes(r["debut"]) - secondes(t["debut"])), i, j)
                    for i, r in enumerate(ref) for j, t in enumerate(test)
                    if (r["code"], r["equipe"]) == (t["code"], t["equipe"])
                    and (r["code"] != "LIBRE" or r["comportement"] == t["comportement"])
                    and abs(secondes(r["debut"]) - secondes(t["debut"])) <= a.tolerance)
    pris_r, pris_t = {}, set()
    for ecart, i, j in paires:
        if i not in pris_r and j not in pris_t:
            pris_r[i] = ecart
            pris_t.add(j)
    print(f"Tolérance ± {a.tolerance:g} s sur le début. Valable seulement si les deux codages couvrent les mêmes intervalles.\n")
    print("| Code | Trouvés | Inventés | Manqués | Précision | Rappel |")
    print("|---|---|---|---|---|---|")
    for c in sorted({o["code"] for o in ref + test}) + ["TOTAL"]:
        def dans(o):
            return c == "TOTAL" or o["code"] == c
        vp = sum(dans(ref[i]) for i in pris_r)
        fp, fn = sum(map(dans, test)) - vp, sum(map(dans, ref)) - vp
        print(f"| {c} | {vp} | {fp} | {fn} | {f'{vp} / {vp + fp}' if vp + fp else 'N/A'} | "
              f"{f'{vp} / {vp + fn}' if vp + fn else 'N/A'} |")
    if pris_r:
        print(f"\nÉcart médian sur le début : {mediane(pris_r.values()):.1f} s")


def cmd_playlist(a):
    duree = infos_video(a.video)["duree_s"]
    lignes = exploitables(observations_sures(a.dossier, duree))
    if a.ids:
        voulus = a.ids.split(",")
        connus = {o["id"]: o for o in lignes}
        absents = [i for i in voulus if i not in connus]
        if absents:
            raise Erreur("observations absentes ou non exploitables : " + ", ".join(absents))
        lignes = [connus[i] for i in voulus]
    if a.phase:
        lignes = [o for o in lignes if o["phase"] == a.phase]
    if a.code:
        lignes = [o for o in lignes if o["code"] == a.code]
    if a.valides:
        lignes = [o for o in lignes if o["statut"] == "valide"]
    if not lignes:
        raise Erreur("aucune observation ne correspond au filtre")
    if not re.fullmatch(r"[\w-]+", a.nom):
        raise Erreur("--nom : lettres, chiffres, tirets uniquement")
    d = Path(a.dossier) / "playlists" / a.nom
    if d.exists():
        raise Erreur(f"playlist déjà existante : {d}")
    d.mkdir(parents=True)
    md = [f"# Playlist : {a.nom}", "", "| # | Obs. | Vidéo | Phase | Comportement | Fait | Statut |",
          "|---|---|---|---|---|---|---|"]
    clips, dico = [], dictionnaire()
    for n, o in enumerate(lignes, 1):
        x = max(0, secondes(o["debut"]) - a.marge)
        y = min(duree, secondes(o["fin"]) + a.marge)
        clip = d / f"{n:02d}_{o['id']}.mp4"
        lancer(["ffmpeg", "-v", "error", "-y", "-ss", x, "-t", y - x, "-i", a.video,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", clip])
        clips.append(clip)
        md.append(f"| {n} | {o['id']} | {o['debut']} – {o['fin']} | {o['phase']} | "
                  f"{etiquette(o, dico)} ({o['realise']}) | {o['fait'].replace('|', '/')} | {o['statut']} |")
    (d / "playlist.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    liste = d / "liste.txt"
    liste.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    lancer(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", liste,
            "-c", "copy", d / "montage.mp4"])
    liste.unlink()
    print(f"{len(clips)} clips + montage : {d}")


def cmd_rapport(a):
    """Chaque [O12] doit exister ; chaque horodatage doit tomber dans une observation citée ou codée."""
    connues = {o["id"]: o for o in observations_sures(a.dossier)}
    texte = Path(a.rapport).read_text(encoding="utf-8")
    pb = []
    refs = set(re.findall(r"\bO\d+\b", texte))
    for r in sorted(refs - connues.keys()):
        pb.append(f"{r} : cité mais absent des observations")
    for r in sorted(refs & connues.keys()):
        if connues[r]["statut"] == "rejete":
            pb.append(f"{r} : cité alors que l'entraîneur l'a rejeté")
    if not refs:
        pb.append("aucune observation citée : le rapport ne repose sur aucune preuve")
    plages = [(secondes(o["debut"]), secondes(o["fin"])) for o in connues.values()]
    for t in sorted(set(re.findall(r"(?<![\d:])\d{1,3}:[0-5]\d(?::[0-5]\d)?(?![\d:])", texte))):
        if not any(x - 1 <= secondes(t) <= y + 1 for x, y in plages):
            pb.append(f"{t} : horodatage sans observation correspondante")
    for n, ligne in enumerate(texte.splitlines(), 1):
        if re.search(r"\d\s?%", ligne) and not re.search(r"\bO\d+\b|\[source", ligne, re.I):
            pb.append(f"ligne {n} : pourcentage sans référence [O..] ni [source : ...]")
    if pb:
        raise Erreur("\n- ".join(["rapport à corriger :"] + pb))
    print(f"OK : {len(refs)} observations citées, toutes retrouvées. "
          "(Contrôle des références, pas de la justesse tactique.)")


def normaliser(t):
    """Minuscules, sans accents, systèmes collés : « 3-4-3 » et « 3:4:3 » donnent « 343 »."""
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"(?<=\d)[-:.+](?=\d)", "", t)


def cmd_memoire(a):
    """Cherche dans les fiches de match puis dans l'index de la bibliothèque."""
    d = Path(a.dossier) if a.dossier else RACINE / "prive" / "memoire"
    fiches, index = d / "fiches-direct.md", d / "index.csv"
    if not fiches.exists() and not index.exists():
        raise Erreur(f"mémoire absente ({d}) : la récupérer sur Drive, voir CLAUDE.md")
    vides = {"les", "des", "une", "nous", "ils", "elles", "sur", "avec", "pas", "contre", "dans", "est", "que", "qui"}
    mots = {m for m in re.findall(r"\w+", normaliser(" ".join(a.mots))) if (len(m) > 2 or (m.isdigit() and len(m) == 2)) and m not in vides}
    if not mots:
        raise Erreur("donner au moins un mot utile (3 lettres ou plus)")

    def score(texte):
        # Préfixe de 5 lettres : « presser » retrouve « pressing ». Un système doit être exact.
        dispo = re.findall(r"\w+", normaliser(texte))
        return sum(any(x == m or (not m.isdigit() and x.startswith(m[:5])) for x in dispo) for m in mots)

    trouvees = []
    if fiches.exists():
        for bloc in re.split(r"(?m)^(?=#{1,2} )", fiches.read_text(encoding="utf-8")):
            if bloc.startswith("## "):
                n = score(" ".join(l for l in bloc.splitlines() if l.startswith(("## ", "mots"))))
                if n:
                    trouvees.append((n, bloc.strip()))
    trouvees.sort(key=lambda x: -x[0])
    for _, bloc in trouvees[:a.max]:
        print(bloc + "\n")
    docs = []
    if index.exists():
        with open(index, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                n = score(f"{r['titre']} {r['theme']} {r['adversaire']}")
                if n:
                    docs.append((n, r))
    docs.sort(key=lambda x: (-x[0], x[1]["vu"] != "oui"))
    for _, r in docs[:a.docs]:
        etat = "" if r["vu"] == "oui" else " (titre seul, contenu non vérifié)"
        print(f"{r['id']} {r['type']} : {r['titre']}{etat}\n  {r['lien']}")
    if not trouvees:
        print("Aucune fiche : la mémoire ne contient pas de réponse écrite à ce problème.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)

    def cmd(nom, f, aide):
        c = s.add_parser(nom, help=aide)
        c.set_defaults(f=f)
        return c
    cmd("diagnostic", cmd_diagnostic, "vérifie l'installation")
    c = cmd("infos", cmd_infos, "durée et format d'une vidéo")
    c.add_argument("video")
    c = cmd("planche", cmd_planche, "mosaïques d'images horodatées")
    c.add_argument("video")
    c.add_argument("--debut", default="0")
    c.add_argument("--fin")
    c.add_argument("--pas", type=float, default=2, help="secondes entre deux images")
    c.add_argument("--colonnes", type=int, default=3)
    c.add_argument("--lignes", type=int, default=3)
    c.add_argument("--largeur", type=int, default=640)
    c.add_argument("--max-images", type=int, default=180)
    c.add_argument("--sortie", required=True)
    c = cmd("nouveau", cmd_nouveau, "crée le dossier privé d'un match")
    c.add_argument("nom")
    c = cmd("verifier", cmd_verifier, "contrôle observations.csv")
    c.add_argument("dossier")
    c.add_argument("--video")
    c = cmd("compter", cmd_compter, "récurrences sur un ou plusieurs matchs")
    c.add_argument("dossiers", nargs="+")
    c = cmd("playlist", cmd_playlist, "découpe les clips et le montage")
    c.add_argument("dossier")
    c.add_argument("video")
    c.add_argument("--nom", required=True)
    c.add_argument("--ids", help="O3,O1,O7 (ordre conservé)")
    c.add_argument("--phase", choices=sorted(PHASES))
    c.add_argument("--code")
    c.add_argument("--valides", action="store_true")
    c.add_argument("--marge", type=float, default=3)
    c = cmd("rapport", cmd_rapport, "vérifie les preuves citées dans un rapport")
    c.add_argument("dossier")
    c.add_argument("rapport")
    c = cmd("valider", cmd_valider, "inscrit la validation (ou le rejet) de l'entraîneur")
    c.add_argument("dossier")
    c.add_argument("ids")
    c.add_argument("--par", required=True)
    c.add_argument("--rejeter", action="store_true")
    c = cmd("gps", cmd_gps, "résume des données GPS par définition compatible")
    c.add_argument("fichier")
    c = cmd("fiabilite", cmd_fiabilite, "compare codage agent et codage humain")
    c.add_argument("reference")
    c.add_argument("agent")
    c.add_argument("--tolerance", type=float, default=2)
    c = cmd("memoire", cmd_memoire, "cherche une réponse dans la mémoire tactique")
    c.add_argument("mots", nargs="+")
    c.add_argument("--max", type=int, default=2, help="nombre de fiches")
    c.add_argument("--docs", type=int, default=5, help="nombre de documents")
    c.add_argument("--dossier")
    a = p.parse_args(argv)
    try:
        a.f(a)
    except Erreur as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
