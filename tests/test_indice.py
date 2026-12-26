"""PFPI. Toutes les valeurs sont inventées pour le test."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import boucle as B
import fiche as F
import indice as I

R, REPS = I.reglage(), [("professionnels", json.loads(I.PROS.read_text(encoding="utf-8")))]
TPI, OII, DII = {"passe_vs_attendu", "pertes", "passe_longue", "dribbles"}, {"xt", "progressives", "passes_avant_tir", "xg", "surface", "decisif"}, {"ballons_gagnes", "degagements", "fautes"}


def brut(poste="MC", q=50, sans=()):
    """Joueur situé au centile q de chaque indicateur (dans le sens favorable)."""
    o = {}
    for k, t in REPS[0][1]["postes"][poste]["indicateurs"].items():
        if k not in sans:
            o[k] = (t["q"][q if I.IND[k][2] > 0 else 100 - q], 1e6)
    return o


class Indice(unittest.TestCase):
    def note(self, b, poste="MC", mn=90, bal=60, reps=REPS, **k):
        return I.noter(R, reps, poste, b, mn, bal, **k)

    def test_poids_demandes(self):
        P = {"GB": [25, 5, 50, 10, 0, 5, 5], "DC": [25, 10, 40, 10, 5, 5, 5], "LAT": [25, 20, 25, 10, 10, 5, 5], "MDC": [30, 15, 25, 15, 5, 5, 5], "MC": [30, 20, 15, 20, 5, 5, 5], "MOC": [30, 35, 10, 10, 5, 5, 5], "AIL": [30, 35, 10, 10, 5, 5, 5], "BU": [25, 45, 5, 10, 5, 5, 5]}
        self.assertEqual({k: v["poids"] for k, v in R["postes"].items()}, P)

    def test_six_est_la_mediane(self):
        for p in ("DC", "LAT", "MDC", "MC", "AIL", "BU"):
            self.assertAlmostEqual(self.note(brut(p), p)["note"], 6, delta=.7, msg=p)
        self.assertGreater(self.note(brut(q=90))["note"], 7.5)
        self.assertLess(self.note(brut(q=10))["note"], 4.5)

    def test_dimension_absente_ne_penalise_pas(self):
        o = self.note(brut())
        n = [q for q in o["dimensions"].values() if q["note"] is not None]
        self.assertIsNone(o["dimensions"]["API"]["note"])
        self.assertAlmostEqual(sum(q["poids_applique"] for q in n), 100, delta=.3)
        self.assertAlmostEqual(o["note"], sum(q["note"] * q["poids"] for q in n) / 85, delta=.06)
        self.assertIn("athlétique", o["justification"])

    def test_pas_de_note_sans_donnees(self):
        for a in (dict(mn=30), dict(mn=None), dict(bal=5)):
            self.assertIsNone(self.note(brut(), **a)["note"])
        for s in (TPI, OII, DII):
            o = self.note(brut(sans=s))
            self.assertIsNone(o["note"])
            self.assertIn("essentielle", o["justification"])

    def test_mentions(self):
        for n, t in ((10, "Exceptionnelle"), (9, "Exceptionnelle"), (8.9, "Excellente"), (7.9, "Bonne"), (6, "Satisfaisante"), (5.9, "Moyenne"), (4, "Insuffisante"), (3.9, "Très insuffisante"), (0, "Très insuffisante")):
            self.assertEqual(I.mention(R, n), t)

    def test_forces_et_axes_disjoints(self):
        o = self.note(brut())
        self.assertEqual((len(o["forces"]), len(o["axes"])), (3, 3))
        self.assertFalse({q["indicateur"] for q in o["forces"]} & {q["indicateur"] for q in o["axes"]})

    def test_peu_d_occasions_ramene_vers_le_repere(self):
        b = brut()
        f = lambda n: I.sous_notes(R, REPS[0][1], "MC", {**b, "dribbles": (100., n)}, "TPI")[-1][2]
        self.assertLess(f(1), f(20))

    def test_bruts_zero_et_absence(self):
        f = lambda D: lambda k: D.get(k, (None, None))
        g = {"minutes_played": (45, None), "total_passes": (30, None), "turnovers": (6, 30), "total_shots": (0, None), "ball_recoveries": (5, None), "goals": (0, 0), "long_pass_accuracy": ("2 sur 4", 4)}
        o = I.bruts(f(g), f({"total_shots": (3, None)}), f({"total_passes": (400, None)}), 90)
        self.assertEqual(o["xg"][0], 0)
        self.assertEqual(o["passe_longue"], (50, 4))
        self.assertAlmostEqual(o["ballons_gagnes"][0], 2.5)
        self.assertAlmostEqual(o["pertes"][0], 20)
        for k in ("xt", "distance_min", "solution_offerte", "passes_avant_tir", "fautes"):
            self.assertNotIn(k, o)
        self.assertEqual(I.bruts(f({"total_passes": (3, None)}), f({}), f({}), 90), {})


class Dossier(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.r = Path(self.t.name)
        self.eq, B.EQUIPE = B.EQUIPE, self.r / "mon-equipe.json"
        self.it, I.INTERNE = I.INTERNE, self.r / "reperes.json"
        B.EQUIPE.write_text(json.dumps({"nom": "Équipe A", "joueurs": {"J07": {"numero": "7", "poste": "Milieu central"}}}), encoding="utf-8")
        self.c = B.ouvrir(self.r / "b.sqlite3")

    def tearDown(self):
        B.EQUIPE, I.INTERNE = self.eq, self.it
        self.c.close()
        self.t.cleanup()

    def match(self, i, plus=0, **m):
        d = self.r / f"m{i}"
        d.mkdir()
        J = {"minutes_played": 90, "touches": 60, "total_passes": 45, "successful_passes": 36, "pass_completion_above_expected": 1. + plus, "turnovers": 10, "long_pass_accuracy": 60., "total_shots": 1, "non_penalty_xg": .1, "xt_added": .1 + plus / 10, "progressive_passes": 4 + plus, "key_passes": 1, "box_touches": 1, "goals": 0, "assists": 0, "ball_recoveries": 6, "interceptions": 1, "successful_tackles": 1, "clearances": 1, "fouls_committed": 1, "offers_received": 35, "xt_received": .3, "xg_chain": .3}
        L = [{"cle": k, "equipe": "nous", "joueur": "7", "valeur": v, "nature": "calculee", "n": 45} for k, v in J.items()]
        L += [{"cle": k, "equipe": e, "joueur": "", "valeur": v, "nature": "annotee", "n": v} for e in ("nous", "adverse") for k, v in (("total_passes", 400), ("successful_passes", 330), ("total_shots", 10))]
        (d / "match.json").write_text(json.dumps({"mon_equipe": True, "equipes": {"nous": {"nom": "Équipe A"}, "adverse": {"nom": "Équipe B"}}, "evenements_couverts": [[0, 5400]], "minutes": {"nous:7": 90}, "effectif": {"7": "J07"}, **m}), encoding="utf-8")
        (d / "analytique.json").write_text(json.dumps({"version": "1.0", "regles": {}, "couverture": {"duree_positions_s": 600, "actions": 900}, "mesures": L}), encoding="utf-8")
        return d

    def noter(self, d):
        N = I.noter_match(d)[0]
        (d / "pfpi.json").write_text(json.dumps(N), encoding="utf-8")
        return N["joueurs"]["nous:7"]

    def test_memoire_et_donnees_perimees(self):
        d = self.match(1)
        o = self.noter(d)
        self.assertEqual(o["poste"], "MC")
        self.assertIsNotNone(o["note"], o["justification"])
        B.ajouter_match(self.c, d, "m1", "2027-01-10")
        self.assertEqual(B.serie(self.c, "pfpi", "nous", "J07")[0]["valeur"], o["note"])
        self.assertEqual(F.lire_mois(self.c, "J07", "2027-01")[0][0]["repere"], o["repere"])
        for p, n in (("staff", True), ("joueur", False)):
            G = F.mois(self.c, "J07", "2027-01", p, self.r / "mois")
            self.assertEqual(G["suivi"][0]["nom"].startswith("PFPI"), n)
        f = d / "analytique.json"
        f.write_text(f.read_text() + " ")
        with self.assertRaises(B.Erreur):
            B.ajouter_match(self.c, d, "m1", "2027-01-10")

    def test_jugement_limite_et_prouve(self):
        d = self.match(1)
        (d / "observations.csv").write_text("id\nO1\nO2\nO3\n", encoding="utf-8")
        f = d / "pfpi-jugements.json"
        P = {"note": 8, "preuves": ["O1", "O2", "O3"], "par": "test"}
        for dim, q in (("TPI", P), ("TII", {**P, "preuves": ["O1", "O2"]}), ("TII", {**P, "preuves": ["O1", "O2", "O9"]}), ("TII", {**P, "note": 11}), ("DQI", {**P, "par": ""})):
            f.write_text(json.dumps({"nous:7": {dim: q}}), encoding="utf-8")
            with self.assertRaises(B.Erreur):
                I.noter_match(d)
        f.write_text(json.dumps({"nous:7": {"TII": P}}), encoding="utf-8")
        self.assertEqual(self.noter(d)["dimensions"]["TII"]["note"], 8)

    def test_poste_inconnu(self):
        B.EQUIPE.write_text(json.dumps({"nom": "Équipe A", "joueurs": {"J07": {"poste": "Milieu"}}}), encoding="utf-8")
        self.assertIsNone(self.noter(self.match(1))["note"])

    def test_calibrage(self):
        for i in range(19):
            B.ajouter_match(self.c, self.match(i, plus=i % 7), f"m{i}", "2027-01-10")
        self.c.commit()
        with self.assertRaises(B.Erreur):
            I.calibrer(self.r / "b.sqlite3", "Test")
        B.ajouter_match(self.c, self.match(19, plus=3), "m19", "2027-01-11")
        I.calibrer(self.r / "b.sqlite3", "Test")
        o = self.noter(self.match(20, plus=3))
        self.assertEqual(o["dimensions"]["TPI"]["source"], "notre équipe")
        self.assertAlmostEqual(o["note"], 6, delta=1)


if __name__ == "__main__":
    unittest.main()
