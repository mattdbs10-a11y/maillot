#!/usr/bin/env python3
"""Mémoire longue et boucle d'amélioration continue. Base : prive/memoire/boucle.sqlite3 (jamais dans Git).

Réservée à NOTRE équipe : le match doit porter "mon_equipe": true et relier chaque numéro à un joueur de mon-equipe.json
("effectif": {"7": "J07", "14": null}). Le joueur garde le même identifiant même si son numéro change.

  match DOSSIER --id 2027-01-16-x --date 2027-01-16 --adversaire X [--competition C --saison S --score 2-1]
  comparer MESURE [--joueur nous:J06 --saison S --du DATE --au DATE]
  probleme "texte" --matchs ID,ID --preuves "O3,O7" [--principe P --priorite 1]
  hypothese PROBLEME "texte" [--contredit "autre explication"]
  relais --de AGENT --a AGENT --sur H3 "demande" | relais --fermer N --reponse "..." --preuves "O12"
  statuer H3 validee|invalidee|ouverte --par NOM --raison "..."     (parole de l'entraîneur)
  objectif PROBLEME "texte" --mesure CLE --sens hausse|baisse [--cible N --joueur nous:J06 --seance ID]
  bilan        évolution des mesures visées avant et après les séances réalisées
  etat         où en est la boucle
"""
import argparse
import datetime as dt
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
RACINE = Path(__file__).resolve().parent.parent
BASE = RACINE / "prive/memoire/boucle.sqlite3"
SEANCES = RACINE / "prive/seances/historique.sqlite3"
EQUIPE = RACINE / "prive/referentiel/mon-equipe.json"
MINI = 3  # matchs comparables de chaque côté avant de parler d'évolution
ETAPES = ["Analyse du match", "Extraction des données", "Analyse collective", "Analyse individuelle", "Identification des problèmes", "Hypothèses tactiques", "Vérification par la vidéo", "Hiérarchisation", "Transmission au coach adjoint", "Conception des séances",
          "Mise en place des situations et jeux", "Enregistrement des séances", "Analyse du match suivant", "Évaluation des progrès", "Ajustement des objectifs"]


class Erreur(Exception):
    pass


def exiger(t, m):
    if not t:
        raise Erreur(m)


def ouvrir(p):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(p)
    c.row_factory = sqlite3.Row
    c.executescript("""PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS matchs(id TEXT PRIMARY KEY, date TEXT NOT NULL, adversaire TEXT, competition TEXT, saison TEXT, score TEXT, duree_s REAL, actions INTEGER, version TEXT, regles TEXT, ajoute TEXT);
    CREATE TABLE IF NOT EXISTS mesures(match TEXT REFERENCES matchs(id) ON DELETE CASCADE, cle TEXT, equipe TEXT, joueur TEXT, valeur REAL, texte TEXT, nature TEXT, n INTEGER, PRIMARY KEY(match,cle,equipe,joueur));
    CREATE TABLE IF NOT EXISTS postes(match TEXT REFERENCES matchs(id) ON DELETE CASCADE, joueur TEXT, poste TEXT, duree REAL, repere TEXT, PRIMARY KEY(match,joueur));
    CREATE TABLE IF NOT EXISTS problemes(id INTEGER PRIMARY KEY, texte TEXT, matchs TEXT, preuves TEXT, principe TEXT, priorite INTEGER, statut TEXT DEFAULT 'ouvert', cree TEXT);
    CREATE TABLE IF NOT EXISTS hypotheses(id INTEGER PRIMARY KEY, probleme INTEGER REFERENCES problemes(id), texte TEXT, contredit TEXT, statut TEXT DEFAULT 'ouverte', par TEXT, raison TEXT, cree TEXT, statue TEXT);
    CREATE TABLE IF NOT EXISTS objectifs(id INTEGER PRIMARY KEY, probleme INTEGER REFERENCES problemes(id), texte TEXT, mesure TEXT, sens TEXT, cible REAL, equipe TEXT, joueur TEXT, seance TEXT, statut TEXT DEFAULT 'en cours', cree TEXT);
    CREATE TABLE IF NOT EXISTS relais(id INTEGER PRIMARY KEY, de TEXT, a TEXT, sur TEXT, demande TEXT, reponse TEXT, preuves TEXT, statut TEXT DEFAULT 'ouvert', cree TEXT, ferme TEXT);
    CREATE TABLE IF NOT EXISTS journal(quand TEXT, quoi TEXT);""")
    return c


def jour():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def date(s):
    try:
        return dt.date.fromisoformat(s).isoformat()
    except (ValueError, TypeError):
        raise Erreur(f"date attendue AAAA-MM-JJ : {s!r}")


def effectif():
    exiger(EQUIPE.exists(), f"{EQUIPE.name} absent de prive/referentiel : l'entraîneur doit d'abord donner son équipe et ses joueurs")
    q = json.loads(EQUIPE.read_text(encoding="utf-8"))
    exiger(q.get("nom") and isinstance(q.get("joueurs"), dict), f"{EQUIPE.name} : clés attendues « nom » et « joueurs »")
    return q


def mon_equipe(dossier):
    """Vrai si « nous » est l'équipe de l'entraîneur dans ce match. Jamais deviné : la clé est obligatoire."""
    f = Path(dossier) / "match.json"
    exiger(f.exists(), f"{f} absent")
    m = json.loads(f.read_text(encoding="utf-8"))
    exiger(isinstance(m.get("mon_equipe"), bool), 'match.json : ajouter "mon_equipe": true (notre équipe, côté « nous ») ou false (autre équipe)')
    if m["mon_equipe"]:
        n, nom = m["equipes"]["nous"]["nom"], effectif()["nom"]
        exiger(n.strip().casefold() == nom.strip().casefold(), f"mon_equipe vaut true, mais « nous » s'appelle {n!r} et notre équipe {nom!r}")
    return m["mon_equipe"]


def identites(dossier, numeros):
    """{numéro du match: identifiant durable, ou None si le joueur ne doit pas être suivi}."""
    m, J = json.loads((Path(dossier) / "match.json").read_text(encoding="utf-8")), effectif()["joueurs"]
    q = {str(k).split(":")[-1]: v for k, v in m.get("effectif", {}).items()}
    absents = sorted(n for n in numeros if n not in q)
    exiger(not absents, f"match.json, clé effectif : joueur(s) non relié(s) : {', '.join(absents)}. Écrire null pour ne pas suivre un joueur.")
    v = [i for n, i in q.items() if i is not None]
    exiger(all(i in J for i in v), "identifiant absent de mon-equipe.json : " + ", ".join(str(i) for i in v if i not in J))
    exiger(len(v) == len(set(v)), "un même joueur est relié à deux numéros dans ce match")
    couv = sum(b - a for a, b in m.get("evenements_couverts") or []) / 60
    couv = m.get("duree_officielle_min") or couv
    trop = [k for k, t in m.get("minutes", {}).items() if couv and float(t) > couv + 1]
    exiger(not trop, f"minutes : {', '.join(trop)} dépasse(nt) les {couv:.0f} min codées. Indiquer les minutes jouées pendant la partie codée, sinon les valeurs pour 90 minutes sont fausses.")
    return q


def distinct(A, Z):
    """1 ou -1 si la moyenne de Z s'écarte de celle de A plus que les variations d'un match à l'autre, sinon 0."""
    m = lambda q: sum(q) / len(q)
    d = m(Z) - m(A)
    sig = (sum((x - m(q)) ** 2 for q in (A, Z) for x in q) / max(len(A) + len(Z) - 2, 1)) ** .5
    return 0 if abs(d) <= 2 * sig * (1 / len(A) + 1 / len(Z)) ** .5 else 1 if d > 0 else -1


def ajouter_match(c, dossier, id, quand, adversaire="", competition="", saison="", score=""):
    f = Path(dossier) / "analytique.json"
    exiger(f.exists(), f"{f} absent : lancer analytique.py calculer")
    S = json.loads(f.read_text(encoding="utf-8"))
    exiger(mon_equipe(dossier), "match d'une autre équipe : il reste isolé et n'entre pas dans la mémoire de nos joueurs")
    qui_est = identites(dossier, {o["joueur"] for o in S["mesures"] if o["equipe"] == "nous" and o["joueur"]})
    nom = lambda o: qui_est[o["joueur"]] if o["equipe"] == "nous" and o["joueur"] else o["joueur"]
    import indice
    m = json.loads((Path(dossier) / "match.json").read_text(encoding="utf-8"))
    postes, duree = {j: indice.poste_de(m, "nous", j) for j in qui_est if qui_est[j]}, sum(b - a for a, b in m.get("evenements_couverts") or []) / 60
    notes = Path(dossier) / "pfpi.json"
    P = json.loads(notes.read_text(encoding="utf-8")) if notes.exists() else {}
    exiger(not P or P["empreinte"] == indice.empreinte(dossier), "pfpi.json ne correspond plus aux données du match : relancer indice.py noter")
    for j, p in postes.items():
        o = P.get("joueurs", {}).get(f"nous:{j}")
        exiger(not o or o["poste"] == p, f"le poste de {j} a changé depuis la note : relancer indice.py noter")
    quand = date(quand)
    if not saison:
        a = int(quand[:4]) - (quand[5:7] < "07")
        saison = f"{a}-{a + 1}"
    with c:
        c.execute("DELETE FROM matchs WHERE id=?", (id,))
        c.execute("DELETE FROM mesures WHERE match=?", (id,))
        c.execute("DELETE FROM postes WHERE match=?", (id,))
        c.execute("INSERT INTO matchs VALUES (?,?,?,?,?,?,?,?,?,?,?)", (id, quand, adversaire, competition, saison, score, S["couverture"]["duree_positions_s"], S["couverture"]["actions"], S["version"], json.dumps(S["regles"], sort_keys=True), jour()))
        L = [(id, o["cle"], o["equipe"], nom(o), o["valeur"] if isinstance(o["valeur"], (int, float)) else None, o["valeur"] if isinstance(o["valeur"], str) else None, o["nature"], o["n"]) for o in S["mesures"] if o["valeur"] is not None and nom(o) is not None]
        for k, o in P.get("joueurs", {}).items():
            e, j = k.split(":")
            if e == "nous" and qui_est.get(j) and o["note"] is not None:
                L += [(id, "pfpi", e, qui_est[j], o["note"], None, "modele", None)] + [(id, f"pfpi_{d.lower()}", e, qui_est[j], q["note"], None, "modele", None) for d, q in o["dimensions"].items() if q["note"] is not None]
        c.executemany("INSERT INTO mesures VALUES (?,?,?,?,?,?,?,?)", L)
        c.executemany("INSERT INTO postes VALUES (?,?,?,?,?)", [(id, qui_est[j], p, duree, P.get("joueurs", {}).get(f"nous:{j}", {}).get("repere")) for j, p in postes.items()])
    return len(L)


def serie(c, cle, equipe="nous", joueur="", saison=None, du=None, au=None):
    q, p = "SELECT m.*, x.valeur, x.texte, x.nature, x.n FROM mesures x JOIN matchs m ON m.id=x.match WHERE x.cle=? AND x.equipe=? AND x.joueur=?", [cle, equipe, joueur]
    for s, v in (("m.saison=?", saison), ("m.date>=?", du), ("m.date<=?", au)):
        if v:
            q += " AND " + s
            p.append(v)
    return c.execute(q + " ORDER BY m.date, m.id", p).fetchall()


def ecarts(L):
    """Raisons qui empêchent de comparer ces matchs."""
    r = []
    if len({x["regles"] for x in L}) > 1:
        r.append("les règles de calcul diffèrent")
    if len({x["version"] for x in L}) > 1:
        r.append("la version du moteur diffère")
    if len({x["nature"] for x in L}) > 1:
        r.append("la nature de la mesure diffère (par exemple estimée puis annotée)")
    d = [x["duree_s"] or 0 for x in L]
    a = [x["actions"] or 0 for x in L]
    if L and (max(d) > 1.5 * max(min(d), 1) or max(a) > 1.5 * max(min(a), 1)):
        r.append("les durées codées ou suivies sont trop différentes")
    return r


def qui(s):
    e, _, j = (s or "nous").partition(":")
    exiger(e in ("nous", "adverse"), "joueur : écrire nous:J06")
    return e, j


def seance(id, base=SEANCES):
    """(statut, date réelle) d'une séance, lue dans la mémoire des séances."""
    if not id or not Path(base).exists():
        return None, None
    import seances
    c = seances.connect(base)
    try:
        s = seances.show(c, id)["session"]
        return s["status"], (s.get("actual") or {}).get("date") or s["planned_date"]
    except ValueError:
        return None, None
    finally:
        c.close()


def evaluer(c, o, base=SEANCES):
    """Verdict prudent : une évolution après la séance n'est jamais une preuve que la séance l'a produite."""
    statut, quand = seance(o["seance"], base)
    if statut != "completed":
        return "séance non réalisée ou non débriefée : rien à évaluer", None, None
    L = serie(c, o["mesure"], o["equipe"], o["joueur"])
    L = [x for x in L if x["valeur"] is not None]
    A, B = [x for x in L if x["date"] < quand], [x for x in L if x["date"] > quand]
    m = lambda Z: sum(x["valeur"] for x in Z) / len(Z) if Z else None
    if min(len(A), len(B)) < MINI:
        return f"trop tôt : {len(A)} match(s) avant, {len(B)} après, {MINI} demandés de chaque côté", m(A), m(B)
    r = ecarts(A + B)
    if r:
        return "comparaison refusée : " + " ; ".join(r), m(A), m(B)
    d = distinct([x["valeur"] for x in A], [x["valeur"] for x in B]) * (1 if o["sens"] == "hausse" else -1)
    if not d:
        return "pas d'évolution distincte des variations d'un match à l'autre", m(A), m(B)
    t = "évolution dans le sens voulu" if d > 0 else "évolution dans le sens contraire"
    if d > 0 and o["cible"] is not None and (m(B) - o["cible"]) * (1 if o["sens"] == "hausse" else -1) >= 0:
        t += ", cible atteinte"
    return t + " (l'adversaire, le score et l'effectif peuvent l'expliquer aussi)", m(A), m(B)


def etat(c, base=SEANCES):
    n = lambda q: c.execute(q).fetchone()[0]
    M, P, H = n("SELECT COUNT(*) FROM matchs"), n("SELECT COUNT(*) FROM problemes"), n("SELECT COUNT(*) FROM hypotheses")
    V = n("SELECT COUNT(*) FROM relais WHERE a='analyste-video' AND statut='fermé'")
    ind = n("SELECT COUNT(DISTINCT match) FROM mesures WHERE joueur<>''")
    O = c.execute("SELECT * FROM objectifs").fetchall()
    S = [seance(o["seance"], base)[0] for o in O if o["seance"]]
    ev = [evaluer(c, o, base)[0] for o in O]
    juges = sum(e.startswith(("évolution", "pas d'évolution")) for e in ev)
    adj = n("SELECT COUNT(*) FROM relais WHERE a='coach-adjoint'")
    aj = n("SELECT COUNT(*) FROM objectifs WHERE statut<>'en cours'")
    v = [M, M, M, ind, P, H, V, n("SELECT COUNT(*) FROM problemes WHERE priorite IS NOT NULL"), adj, sum(s is not None for s in S), sum(s == "completed" for s in S), sum(s == "completed" for s in S), max(0, M - 1), juges, aj]
    return list(zip(ETAPES, v))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--base", default=BASE, type=Path)
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("match")
    q.add_argument("dossier")
    for a in ("id", "date"):
        q.add_argument("--" + a, required=True)
    for a in ("adversaire", "competition", "saison", "score"):
        q.add_argument("--" + a, default="")
    q = s.add_parser("comparer")
    q.add_argument("mesure")
    q.add_argument("--joueur", default="nous")
    for a in ("saison", "du", "au"):
        q.add_argument("--" + a)
    q = s.add_parser("probleme")
    q.add_argument("texte")
    q.add_argument("--matchs", required=True)
    q.add_argument("--preuves", required=True)
    q.add_argument("--principe", default="")
    q.add_argument("--priorite", type=int)
    q = s.add_parser("hypothese")
    q.add_argument("probleme", type=int)
    q.add_argument("texte")
    q.add_argument("--contredit", default="")
    q = s.add_parser("statuer")
    q.add_argument("id")
    q.add_argument("statut", choices=["validee", "invalidee", "ouverte"])
    q.add_argument("--par", required=True)
    q.add_argument("--raison", required=True)
    q = s.add_parser("relais")
    q.add_argument("demande", nargs="?")
    for a in ("de", "sur", "reponse", "preuves"):
        q.add_argument("--" + a, default="")
    q.add_argument("--a", dest="vers", default="")
    q.add_argument("--fermer", type=int)
    q = s.add_parser("objectif")
    q.add_argument("probleme", type=int)
    q.add_argument("texte")
    q.add_argument("--mesure", required=True)
    q.add_argument("--sens", required=True, choices=["hausse", "baisse"])
    q.add_argument("--cible", type=float)
    q.add_argument("--joueur", default="nous")
    q.add_argument("--seance", default="")
    q = s.add_parser("ajuster")
    q.add_argument("id", type=int)
    q.add_argument("--statut", choices=["en cours", "atteint", "abandonné", "modifié"], required=True)
    q.add_argument("--par", required=True)
    q.add_argument("--raison", required=True)
    s.add_parser("bilan")
    s.add_parser("etat")
    a = p.parse_args(argv)
    c = None
    try:
        c = ouvrir(a.base)
        import metriques
        dico = metriques.lire()
        existe = lambda t, i: exiger(c.execute(f"SELECT 1 FROM {t} WHERE id=?", (i,)).fetchone(), f"{t} : numéro {i} inconnu")
        if a.cmd == "match":
            n = ajouter_match(c, a.dossier, a.id, a.date, a.adversaire, a.competition, a.saison, a.score)
            print(f"{a.id} enregistré : {n} mesures.")
        elif a.cmd == "comparer":
            exiger(a.mesure in dico, f"mesure inconnue : {a.mesure}. Chercher : metriques.py chercher")
            cle = dico[a.mesure]["voir"] or a.mesure
            L = serie(c, cle, *qui(a.joueur), a.saison, a.du, a.au)
            print(f"{dico[cle]['nom']} ({dico[cle]['unite']}), {a.joueur}")
            for x in L:
                print(f"  {x['date']}  {x['id']:<32} {x['texte'] if x['valeur'] is None else round(x['valeur'], 3)}  n={x['n']}  {x['nature']}")
            r = ecarts(L)
            print("Aucun match enregistré avec cette mesure." if not L else "Non comparables : " + " ; ".join(r) if r else f"{len(L)} match(s) : pas de tendance avant {MINI}." if len(L) < MINI else "Comparables sur la méthode. L'adversaire et le score restent à prendre en compte.")
        elif a.cmd == "probleme":
            ids = [m.strip() for m in a.matchs.split(",") if m.strip()]
            for m in ids:
                exiger(c.execute("SELECT 1 FROM matchs WHERE id=?", (m,)).fetchone(), f"match inconnu : {m}")
            exiger(a.preuves.strip(), "preuves obligatoires : observations ou mesures")
            i = c.execute("INSERT INTO problemes(texte,matchs,preuves,principe,priorite,cree) VALUES (?,?,?,?,?,?)", (a.texte, ",".join(ids), a.preuves, a.principe, a.priorite, jour())).lastrowid
            print(f"P{i} ouvert, vu dans {len(ids)} match(s).")
        elif a.cmd == "hypothese":
            existe("problemes", a.probleme)
            i = c.execute("INSERT INTO hypotheses(probleme,texte,contredit,cree) VALUES (?,?,?,?)", (a.probleme, a.texte, a.contredit, jour())).lastrowid
            print(f"H{i} ouverte." + ("" if a.contredit else " Ajouter une explication contraire (--contredit) avant de la présenter."))
        elif a.cmd == "statuer":
            i = int(a.id.lstrip("Hh"))
            existe("hypotheses", i)
            exiger(a.par.strip() and a.raison.strip(), "nom et raison obligatoires")
            c.execute("UPDATE hypotheses SET statut=?, par=?, raison=?, statue=? WHERE id=?", ({"validee": "validée", "invalidee": "invalidée", "ouverte": "ouverte"}[a.statut], a.par, a.raison, jour(), i))
            c.execute("INSERT INTO journal VALUES (?,?)", (jour(), f"H{i} {a.statut} par {a.par} : {a.raison}"))
            print(f"H{i} {a.statut} par {a.par}.")
        elif a.cmd == "relais":
            if a.fermer:
                existe("relais", a.fermer)
                exiger(a.reponse and a.preuves, "fermer un relais demande --reponse et --preuves (« non visible » est une réponse)")
                c.execute("UPDATE relais SET reponse=?, preuves=?, statut='fermé', ferme=? WHERE id=?", (a.reponse, a.preuves, jour(), a.fermer))
                print(f"R{a.fermer} fermé.")
            elif a.demande:
                agents = {f.stem for f in (RACINE / ".claude/agents").glob("*.md")} | {"entraineur"}
                exiger(a.de in agents and a.vers in agents, f"agents possibles : {', '.join(sorted(agents))}")
                i = c.execute("INSERT INTO relais(de,a,sur,demande,cree) VALUES (?,?,?,?,?)", (a.de, a.vers, a.sur, a.demande, jour())).lastrowid
                print(f"R{i} ouvert : {a.de} vers {a.vers}.")
            else:
                L = c.execute("SELECT * FROM relais WHERE statut='ouvert'" + (" AND a=?" if a.vers else ""), (a.vers,) if a.vers else ()).fetchall()
                print("\n".join(f"R{x['id']} {x['de']} > {x['a']} [{x['sur']}] {x['demande']}" for x in L) or "Aucun relais ouvert.")
        elif a.cmd == "objectif":
            existe("problemes", a.probleme)
            exiger(a.mesure in dico and (dico[dico[a.mesure]["voir"] or a.mesure]["statut"] in ("calculé", "annotation")), f"{a.mesure} : mesure inconnue ou non mesurable aujourd'hui")
            e, j = qui(a.joueur)
            i = c.execute("INSERT INTO objectifs(probleme,texte,mesure,sens,cible,equipe,joueur,seance,cree) VALUES (?,?,?,?,?,?,?,?,?)", (a.probleme, a.texte, dico[a.mesure]["voir"] or a.mesure, a.sens, a.cible, e, j, a.seance, jour())).lastrowid
            print(f"Objectif {i} : {a.sens} de « {dico[dico[a.mesure]['voir'] or a.mesure]['nom']} ».")
        elif a.cmd == "ajuster":
            existe("objectifs", a.id)
            c.execute("UPDATE objectifs SET statut=? WHERE id=?", (a.statut, a.id))
            c.execute("INSERT INTO journal VALUES (?,?)", (jour(), f"objectif {a.id} {a.statut} par {a.par} : {a.raison}"))
            print(f"Objectif {a.id} : {a.statut}.")
        elif a.cmd == "bilan":
            for x in c.execute("SELECT * FROM problemes ORDER BY priorite IS NULL, priorite, id"):
                print(f"P{x['id']} [{x['statut']}] {x['texte']} (matchs : {x['matchs']} ; preuves : {x['preuves']})")
                for h in c.execute("SELECT * FROM hypotheses WHERE probleme=?", (x["id"],)):
                    print(f"   H{h['id']} [{h['statut']}] {h['texte']}" + (f" / contre : {h['contredit']}" if h["contredit"] else ""))
                for o in c.execute("SELECT * FROM objectifs WHERE probleme=?", (x["id"],)):
                    v, m0, m1 = evaluer(c, o)
                    f = lambda q: "–" if q is None else f"{q:.3g}"
                    print(f"   Objectif {o['id']} [{o['statut']}] {o['texte']} · {dico[o['mesure']]['nom']} ({o['sens']}) avant {f(m0)}, après {f(m1)} : {v}")
        else:
            for i, (n, v) in enumerate(etat(c), 1):
                print(f"{i:>2}. {n:<40} {v or 'à faire'}")
            r = c.execute("SELECT COUNT(*) FROM relais WHERE statut='ouvert'").fetchone()[0]
            print(f"Relais ouverts entre agents : {r}")
        c.commit()
    except (Erreur, ValueError, sqlite3.Error, OSError) as e:
        print("ERREUR :", e, file=sys.stderr)
        return 1
    finally:
        if c:
            c.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
