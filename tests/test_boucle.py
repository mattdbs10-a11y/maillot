import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import boucle as B
import metriques
import roles


def dossier(d, v, regles=None, duree=600):
    d.mkdir(parents=True)
    S = {"version": "1.0", "regles": regles or {"a": 1}, "couverture": {"duree_positions_s": duree, "actions": 200},
         "mesures": [{"cle": "pressing_success_rate", "equipe": "nous", "joueur": "", "valeur": v, "nature": "estimee", "n": 30}, {"cle": "possession_starting_zone", "equipe": "nous", "joueur": "", "valeur": "axe (3)", "nature": "calculee", "n": 3},
                     {"cle": "pitch_control", "equipe": "nous", "joueur": "", "valeur": None, "nature": "indisponible", "n": None}]}
    (d / "match.json").write_text(json.dumps({"mon_equipe": True, "equipes": {"nous": {"nom": "Équipe A"}}}), encoding="utf-8")
    (d / "analytique.json").write_text(json.dumps(S), encoding="utf-8")
    return d


class Boucle(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.r = Path(self.t.name)
        self.eq, B.EQUIPE = B.EQUIPE, self.r / "mon-equipe.json"
        B.EQUIPE.write_text(json.dumps({"nom": "Équipe A", "joueurs": {"J07": {"numero": "7"}, "J08": {}}}), encoding="utf-8")
        self.c = B.ouvrir(self.r / "b.sqlite3")
        self.o = {"mesure": "pressing_success_rate", "equipe": "nous", "joueur": "", "sens": "hausse", "cible": 30, "seance": "S1"}
        self.vrai, B.seance = B.seance, lambda id, base=None: ("completed", "2027-02-01") if id == "S1" else ("draft", "2027-02-01")

    def tearDown(self):
        B.seance = self.vrai
        B.EQUIPE = self.eq
        self.c.close()
        self.t.cleanup()

    def matchs(self, L):
        for i, (d, v, *k) in enumerate(L):
            B.ajouter_match(self.c, dossier(self.r / str(i), v, **(k[0] if k else {})), f"m{i}", d)

    def test_match_et_indisponible_non_stocke(self):
        self.matchs([("2027-01-10", 20.)])
        self.assertEqual(self.c.execute("SELECT COUNT(*) FROM mesures").fetchone()[0], 2)
        self.assertEqual(self.c.execute("SELECT saison FROM matchs").fetchone()[0], "2026-2027")

    def test_trop_tot(self):
        self.matchs([("2027-01-10", 20.), ("2027-02-10", 40.)])
        self.assertIn("trop tôt", B.evaluer(self.c, self.o)[0])

    def test_evolution(self):
        self.matchs([("2027-01-%02d" % d, v) for d, v in ((3, 20.), (10, 21.), (17, 19.))] + [("2027-02-%02d" % d, v) for d, v in ((7, 35.), (14, 36.), (21, 34.))])
        v, a, b = B.evaluer(self.c, self.o)
        self.assertIn("sens voulu, cible atteinte", v)
        self.assertAlmostEqual(a, 20)
        self.assertIn("sens contraire", B.evaluer(self.c, {**self.o, "sens": "baisse"})[0])

    def test_bruit(self):
        self.matchs([("2027-01-%02d" % d, v) for d, v in ((3, 10.), (10, 40.), (17, 22.))] + [("2027-02-%02d" % d, v) for d, v in ((7, 35.), (14, 12.), (21, 31.))])
        self.assertIn("pas d'évolution", B.evaluer(self.c, self.o)[0])

    def test_comparaison_refusee(self):
        self.matchs([("2027-01-%02d" % d, 20.) for d in (3, 10, 17)] + [("2027-02-%02d" % d, 35., {"regles": {"a": 2}}) for d in (7, 14, 21)])
        self.assertIn("refusée", B.evaluer(self.c, self.o)[0])

    def test_seance_non_realisee(self):
        self.assertIn("non réalisée", B.evaluer(self.c, {**self.o, "seance": "S2"})[0])

    def test_quinze_etapes(self):
        self.assertEqual(len(B.etat(self.c)), 15)

    def test_commandes(self):
        b = ["--base", str(self.r / "c.sqlite3")]
        d = dossier(self.r / "x", 20.)
        self.assertEqual(B.main(b + ["match", str(d), "--id", "m", "--date", "2027-01-10"]), 0)
        self.assertEqual(B.main(b + ["probleme", "texte", "--matchs", "inconnu", "--preuves", "O1"]), 1)
        self.assertEqual(B.main(b + ["probleme", "texte", "--matchs", "m", "--preuves", "O1"]), 0)
        self.assertEqual(B.main(b + ["hypothese", "1", "cause", "--contredit", "autre"]), 0)
        self.assertEqual(B.main(b + ["statuer", "H1", "validee", "--par", " ", "--raison", "x"]), 1)
        self.assertEqual(B.main(b + ["statuer", "H1", "validee", "--par", "Pep", "--raison", "vu trois fois"]), 0)
        self.assertEqual(B.main(b + ["relais", "--de", "analyste-tactique", "--a", "analyste-video", "--sur", "H1", "revoir 12:10"]), 0)
        self.assertEqual(B.main(b + ["relais", "--fermer", "1", "--reponse", "vu"]), 1)
        self.assertEqual(B.main(b + ["relais", "--fermer", "1", "--reponse", "vu", "--preuves", "O4"]), 0)
        self.assertEqual(B.main(b + ["objectif", "1", "t", "--mesure", "xt_prevented", "--sens", "baisse"]), 1)
        self.assertEqual(B.main(b + ["objectif", "1", "t", "--mesure", "pressing_success", "--sens", "hausse"]), 0)
        c = sqlite3.connect(self.r / "c.sqlite3")
        self.assertEqual(c.execute("SELECT statut FROM hypotheses").fetchone()[0], "validée")
        self.assertEqual(c.execute("SELECT mesure FROM objectifs").fetchone()[0], "successful_pressures")
        c.close()
        for q in (["bilan"], ["etat"], ["comparer", "pressing_success_rate"]):
            self.assertEqual(B.main(b + q), 0)


class Dictionnaire(unittest.TestCase):
    def test_coherent_et_complet(self):
        D = metriques.lire()
        self.assertEqual(metriques.verifier(D), [])
        self.assertGreaterEqual(sum(bool(l["original"]) for l in D.values()), 1139, "un élément du cahier des charges a disparu")

    def test_documents_a_jour(self):
        R, t = metriques.RACINE, tempfile.TemporaryDirectory()
        metriques.RACINE = Path(t.name)
        try:
            metriques.documenter(metriques.lire())
            for f in ("METRICS_DICTIONARY.md", "IMPLEMENTATION_STATUS.md"):
                self.assertEqual((Path(t.name) / f).read_text(encoding="utf-8"), (R / f).read_text(encoding="utf-8"), f"{f} : relancer metriques.py documenter")
        finally:
            metriques.RACINE = R
            t.cleanup()


class Roles(unittest.TestCase):
    def test_bibliotheque(self):
        B_, D = roles.bibliotheque(), metriques.lire()
        self.assertEqual(len(B_["roles"]), 59)
        for k, r in B_["roles"].items():
            self.assertIn(r["famille"], B_["familles"])
            self.assertTrue(set(roles.poids(B_, k)) <= set(D), k)

    def test_score_refuse_puis_calcule(self):
        B_ = roles.bibliotheque()
        P = roles.poids(B_, "holding_midfielder")
        M = [{"cle": k, "equipe": "nous", "joueur": "6", "valeur": 5., "nature": "estimee", "n": 9} for k in P]
        self.assertIsNone(roles.profil(M, "nous", "6", "holding_midfielder", [], B_)["score"])
        ref = [{k: float(i) for k in P} for i in range(10)]
        r = roles.profil(M, "nous", "6", "holding_midfielder", ref, B_)
        self.assertTrue(40 < r["score"] < 60)
        self.assertIsNone(roles.profil(M[:3], "nous", "6", "holding_midfielder", ref, B_)["score"])
        B_["score"]["actif"] = False
        self.assertIsNone(roles.profil(M, "nous", "6", "holding_midfielder", ref, B_)["score"])


if __name__ == "__main__":
    unittest.main()
