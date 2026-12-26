#!/usr/bin/env python3
"""Dictionnaire des mesures : modeles/metriques.csv (source unique).

  chercher MOTS          définition, calcul, limites et statut
  statut                 combien sont calculées, annotées, absentes
  documenter             régénère METRICS_DICTIONARY.md et IMPLEMENTATION_STATUS.md
  verifier               cohérence du dictionnaire
"""
import argparse
import csv
import sys
import unicodedata
from collections import Counter, OrderedDict
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
F = RACINE / "modeles/metriques.csv"
CHAMPS = "cle,original,section,module,type,niveau,nom,unite,definition,calcul,interet,donnees,acces,conditions,limites,visualisation,responsable,utilisateurs,statut,voir".split(",")
STATUTS = OrderedDict([("calculé", "calculé par les outils dès que les données sont là"), ("intégré", "fonction, filtre ou paramètre présent dans les outils"), ("couvert", "lu à travers la mesure la plus proche, indiquée dans « voir »"), ("annotation", "à relever à la main dans la vidéo, puis à inscrire dans mesures_annotees.csv"),
                       ("à développer", "calculable avec nos données, pas encore programmé"), ("modèle à entraîner", "demande un apprentissage que nos données ne permettent pas encore"), ("donnée absente", "demande une donnée que la vidéo seule ne fournit pas")])
NATURES = {"mesuree": "mesurée", "annotee": "annotée", "calculee": "calculée", "estimee": "estimée", "modele": "modèle", "indisponible": "indisponible"}
ACCES = {"direct", "annotation vidéo", "données événementielles", "tracking", "modèle entraîné", "indisponible"}


def lire(f=F):
    with open(f, newline="", encoding="utf-8") as h:
        return OrderedDict((l["cle"], l) for l in csv.DictReader(h))


def plat(s):
    return unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()


def verifier(D):
    P = []
    for c, l in D.items():
        if list(l) != CHAMPS:
            P.append(f"{c} : colonnes")
        if l["statut"] not in STATUTS:
            P.append(f"{c} : statut {l['statut']!r}")
        if l["acces"] not in ACCES:
            P.append(f"{c} : accès {l['acces']!r}")
        if l["voir"] and (l["voir"] not in D or D[l["voir"]]["statut"] != "calculé" and D[l["voir"]]["statut"] != "annotation"):
            P.append(f"{c} : renvoi {l['voir']!r}")
        if (l["statut"] == "couvert") != bool(l["voir"]):
            P.append(f"{c} : renvoi manquant ou en trop")
        vides = [k for k in ("nom", "definition", "module", "type", "responsable") if not l[k]]
        if l["type"] == "mesure":
            vides += [k for k in CHAMPS if not l[k] and k not in ("voir", "section", "original", "niveau") and k not in vides]
        if vides:
            P.append(f"{c} : vide : {', '.join(vides)}")
    return P


def documenter(D):
    n = Counter(l["statut"] for l in D.values())
    e = lambda s: s.replace("|", "/")
    entete = "Fichier produit par `python3 outils/metriques.py documenter` à partir de `modeles/metriques.csv`. Ne pas modifier à la main.\n\n"
    T = ["# Dictionnaire des mesures\n", entete, f"{len(D)} entrées. Recherche : `python3 outils/metriques.py chercher pressing`.\n\n",
         "Deux informations séparées : le **statut** dit si l'outil sait produire la mesure ; la **nature**, écrite à côté de chaque valeur, dit comment elle a été obtenue (annotée, calculée, estimée par la vidéo, issue d'un modèle, indisponible). Aucune valeur n'est « mesurée » au sens d'un capteur : nous travaillons sur la vidéo.\n\n"]
    for m in OrderedDict((l["module"], 0) for l in D.values()):
        L = [l for l in D.values() if l["module"] == m]
        mes = [l for l in L if l["type"] == "mesure"]
        T.append(f"## {m}\n\n")
        if mes:
            G = OrderedDict()
            for l in mes:
                G.setdefault((l["interet"], l["donnees"], l["conditions"], l["limites"], l["responsable"], l["utilisateurs"]), []).append(l)
            for (i, d, c, li, r, u), Z in G.items():
                T.append(f"**Intérêt** : {i}  \n**Données** : {d}  \n**Valide si** : {c}  \n**Limites** : {li}  \n**Responsable** : `{r}`, utilisé par {u}\n\n| Mesure | Unité | Définition | Calcul | Accès | Visualisation | Statut |\n|---|---|---|---|---|---|---|\n")
                T += [f"| **{e(l['nom'])}**<br>`{l['cle']}` | {e(l['unite'])} | {e(l['definition'])} | {e(l['calcul'])} | {l['acces']} | {e(l['visualisation'])} | {l['statut']}{' : `' + l['voir'] + '`' if l['voir'] else ''} |\n" for l in Z]
                T.append("\n")
        A = [l for l in L if l["type"] != "mesure"]
        if A:
            T.append("| Élément | Type | Où et comment | Statut |\n|---|---|---|---|\n")
            T += [f"| {e(l['original'] or l['nom'])} | {l['type']} | {e(l['definition'])} | {l['statut']}{' : `' + l['voir'] + '`' if l['voir'] else ''} |\n" for l in A]
            T.append("\n")
    (RACINE / "METRICS_DICTIONARY.md").write_text("".join(T), encoding="utf-8")
    S = ["# État de l'intégration\n\n", entete, "| Statut | Éléments | Sens |\n|---|---|---|\n"] + [f"| {k} | {n[k]} | {v} |\n" for k, v in STATUTS.items()] + [f"| **total** | **{len(D)}** | |\n\n## Par module\n\n| Module | " + " | ".join(STATUTS) + " |\n|---|" + "---|" * len(STATUTS) + "\n"]
    for m in OrderedDict((l["module"], 0) for l in D.values()):
        k = Counter(l["statut"] for l in D.values() if l["module"] == m)
        S.append(f"| {m} | " + " | ".join(str(k[s] or "") for s in STATUTS) + " |\n")
    S.append("\n« Calculé » veut dire que l'outil sait le faire. La valeur n'apparaît que si le match contient les données demandées. Un test vérifie que chaque entrée « calculé » sort réellement du moteur.\n")
    for s, t in (("annotation", "À relever à la main"), ("à développer", "Calculable, pas encore programmé"), ("modèle à entraîner", "Modèles à entraîner"), ("donnée absente", "Donnée que la vidéo seule ne donne pas")):
        S.append(f"\n## {t}\n\n| Élément | Ce qui manque |\n|---|---|\n")
        S += [f"| {e(l['nom'])} (`{l['cle']}`) | {e(l['donnees'] or l['definition'])} |\n" for l in D.values() if l["statut"] == s]
    (RACINE / "IMPLEMENTATION_STATUS.md").write_text("".join(S), encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("chercher").add_argument("mots", nargs="+")
    for c in ("statut", "documenter", "verifier"):
        s.add_parser(c)
    a = p.parse_args(argv)
    D = lire()
    if a.cmd == "chercher":
        R = [l for l in D.values() if all(plat(m) in plat(" ".join((l["cle"], l["original"], l["nom"], l["module"], l["definition"]))) for m in a.mots)]
        for l in R[:25]:
            print(f"{l['nom']} [{l['cle']}] · {l['unite']} · {l['statut']}{' : voir ' + l['voir'] if l['voir'] else ''}\n  {l['definition']}\n  Calcul : {l['calcul']}\n  Données : {l['donnees']}\n  Limites : {l['limites']}\n")
        print(f"{len(R)} résultat(s)." + (" Les 25 premiers sont affichés." if len(R) > 25 else ""))
        return 0
    P = verifier(D)
    for x in P:
        print("ERREUR :", x, file=sys.stderr)
    if P:
        return 1
    if a.cmd == "documenter":
        documenter(D)
        print("Écrit : METRICS_DICTIONARY.md, IMPLEMENTATION_STATUS.md")
    else:
        for k, v in Counter(l["statut"] for l in D.values()).most_common():
            print(f"{v:>5}  {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
