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
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHAMPS = ["id", "debut", "fin", "equipe", "joueurs", "phase", "comportement", "principe",
          "zone", "fait", "interpretation", "visibilite", "decision", "resultat",
          "statut", "valide_par"]
PHASES = {"org_off", "org_def", "trans_off", "trans_def", "cpa_off", "cpa_def"}
VALEURS = {
    "equipe": {"nous", "adverse"},
    "phase": PHASES,
    "visibilite": {"complete", "partielle", "insuffisante"},
    "decision": {"adaptee", "discutable", "inadaptee", "non_jugeable", ""},
    "resultat": {"reussi", "echoue", "neutre", "non_visible", ""},
    "statut": {"hypothese", "valide", "rejete"},
}
POLICE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


class Erreur(Exception):
    pass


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


def lire(dossier):
    f = Path(dossier) / "observations.csv"
    if not f.is_file():
        raise Erreur(f"fichier absent : {f}")
    with f.open(encoding="utf-8-sig", newline="") as h:
        r = csv.DictReader(h)
        manquants = [c for c in CHAMPS if c not in (r.fieldnames or [])]
        if manquants:
            raise Erreur("colonnes manquantes : " + ", ".join(manquants))
        lignes = []
        for n, ligne in enumerate(r, 2):
            if None in ligne or None in ligne.values():
                raise Erreur(f"ligne {n} : nombre de colonnes incorrect (texte avec virgule sans guillemets ?)")
            lignes.append({k: v.strip() for k, v in ligne.items()})
        return lignes


def controler(lignes, duree=None):
    pb, vus = [], set()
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
        for champ in ("fait", "comportement"):
            if not o[champ]:
                pb.append(f"{i} : {champ} vide")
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
    return [o for o in lignes if o["statut"] != "rejete" and o["visibilite"] != "insuffisante"]


def observations_sures(dossier, duree=None):
    lignes = lire(dossier)
    pb = controler(lignes, duree)
    if pb:
        raise Erreur("observations invalides :\n- " + "\n- ".join(pb))
    return lignes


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
    police = f"fontfile={POLICE}:" if Path(POLICE).exists() else ""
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
    print(d)


def cmd_verifier(a):
    lignes = lire(a.dossier)
    duree = infos_video(a.video)["duree_s"] if a.video else None
    pb = controler(lignes, duree)
    if pb:
        raise Erreur("\n- ".join(["observations invalides :"] + pb))
    print(f"OK : {len(lignes)} observations, dont {len(exploitables(lignes))} exploitables"
          + ("" if a.video else " (bornes non vérifiées : pas de --video)"))


def cmd_compter(a):
    """Récurrence : toujours « X sur N observations codées », jamais une fréquence de match."""
    groupes, total = defaultdict(list), 0
    for d in a.dossiers:
        for o in exploitables(observations_sures(d)):
            total += 1
            groupes[(o["equipe"], o["phase"], o["comportement"])].append((Path(d).name, o))
    print(f"{total} observations exploitables, {len(a.dossiers)} match(s). "
          "Comptages limités aux séquences codées : ce ne sont pas des fréquences de match.\n")
    print("| Équipe | Phase | Comportement | N | Matchs | Validées | Décisions adaptées / jugées | Références |")
    print("|---|---|---|---|---|---|---|---|")
    for (e, p, c), v in sorted(groupes.items(), key=lambda x: (-len(x[1]), x[0])):
        jugees = [o for _, o in v if o["decision"] not in ("", "non_jugeable")]
        ok = sum(o["decision"] == "adaptee" for o in jugees)
        refs = ", ".join(f"{m}:{o['id']}" if len(a.dossiers) > 1 else o["id"] for m, o in v)
        print(f"| {e} | {p} | {c} | {len(v)} | {len({m for m, _ in v})} | "
              f"{sum(o['statut'] == 'valide' for _, o in v)} | {ok} / {len(jugees)} | {refs} |")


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
    if a.comportement:
        lignes = [o for o in lignes if o["comportement"] == a.comportement]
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
    clips = []
    for n, o in enumerate(lignes, 1):
        x = max(0, secondes(o["debut"]) - a.marge)
        y = min(duree, secondes(o["fin"]) + a.marge)
        clip = d / f"{n:02d}_{o['id']}.mp4"
        lancer(["ffmpeg", "-v", "error", "-y", "-ss", x, "-t", y - x, "-i", a.video,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-ar", "48000", "-ac", "2", clip])
        clips.append(clip)
        md.append(f"| {n} | {o['id']} | {o['debut']} – {o['fin']} | {o['phase']} | "
                  f"{o['comportement']} | {o['fait'].replace('|', '/')} | {o['statut']} |")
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


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)

    def cmd(nom, f, aide):
        c = s.add_parser(nom, help=aide)
        c.set_defaults(f=f)
        return c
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
    c.add_argument("--comportement")
    c.add_argument("--valides", action="store_true")
    c.add_argument("--marge", type=float, default=3)
    c = cmd("rapport", cmd_rapport, "vérifie les preuves citées dans un rapport")
    c.add_argument("dossier")
    c.add_argument("rapport")
    a = p.parse_args(argv)
    try:
        a.f(a)
    except Erreur as e:
        print(f"ERREUR : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
