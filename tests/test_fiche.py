"""Fiches et suivi mensuel. Toutes les valeurs sont inventées pour le test."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import boucle as B
import fiche as F
import metriques

CLES = {k for _, _, ks, _ in F.SUIVI for k in ks}


def match(d, i, numero="7", mon=True, effectif=None, minutes=90, couvert=5400, nom="Équipe A", regles=None, **v):
    d.mkdir(parents=True)
    m = {"titre": f"Match {i}", "mon_equipe": mon, "equipes": {"nous": {"nom": nom}, "adverse": {"nom": "Équipe B"}}, "evenements_couverts": [[0, couvert]], "minutes": {f"nous:{numero}": minutes}, "effectif": effectif if effectif is not None else {numero: "J07"}}
    if mon is None:
        del m["mon_equipe"]
    b = {"touches": 50, "successful_passes": 30, "total_passes": 40, "progressive_passes": 5, "line_breaking_passes": 4, "ball_recoveries": 6, "turnovers": 8, "pressures": 9, "total_shots": 1, "key_passes": 1, "distance_per_minute": 105., "minutes_played": minutes, **v}
    (d / "match.json").write_text(json.dumps(m), encoding="utf-8")
    (d / "analytique.json").write_text(json.dumps({"version": "1.0", "regles": regles or {}, "couverture": {"duree_positions_s": 600, "actions": 900}, "mesures": [{"cle": k, "equipe": "nous", "joueur": numero, "valeur": q, "nature": "annotee", "n": 9} for k, q in b.items()]}), encoding="utf-8")
    return d


class Fiches(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.r = Path(self.t.name)
        self.eq, B.EQUIPE = B.EQUIPE, self.r / "mon-equipe.json"
        B.EQUIPE.write_text(json.dumps({"nom": "Équipe A", "couleur": "#1f4f8f", "joueurs": {"J07": {"nom": "Joueur test", "numero": "7", "poste": "Milieu"}, "J08": {}}}), encoding="utf-8")
        self.c = B.ouvrir(self.r / "b.sqlite3")

    def tearDown(self):
        B.EQUIPE = self.eq
        self.c.close()
        self.t.cleanup()

    def ajoute(self, date, **k):
        n = len(list(self.r.glob("m*"))) + 1
        return B.ajouter_match(self.c, match(self.r / f"m{n}", n, **k), f"m{n}", date, "Adversaire")

    def test_cles_connues(self):
        D = metriques.lire()
        for k in CLES | {k for _, L in F.PROFIL for k, _ in L}:
            self.assertEqual(D[k]["statut"], "calculé", k)

    def test_autre_equipe_jamais_en_memoire(self):
        for k in ({"mon": False}, {"mon": None}, {"nom": "Équipe Z"}):
            with self.assertRaises(B.Erreur):
                self.ajoute("2027-01-10", **k)
        self.assertEqual(self.c.execute("SELECT COUNT(*) FROM mesures").fetchone()[0], 0)

    def test_numero_change_joueur_reste(self):
        self.ajoute("2027-01-10")
        self.ajoute("2027-01-17", numero="14", effectif={"14": "J07"})
        self.assertEqual(len(B.serie(self.c, "touches", "nous", "J07")), 2)

    def test_joueur_non_relie_ou_non_suivi(self):
        with self.assertRaises(B.Erreur):
            self.ajoute("2027-01-10", effectif={})
        self.assertEqual(self.ajoute("2027-01-10", effectif={"7": None}), 0)

    def test_minutes_au_dela_du_code(self):
        with self.assertRaises(B.Erreur):
            self.ajoute("2027-01-10", couvert=900)

    def test_pour_90(self):
        self.assertAlmostEqual(F.valeur({"touches": 20}, "90", ["touches"], 45), 40)
        self.assertIsNone(F.valeur({}, "90", ["touches"], 90))
        self.assertIsNone(F.valeur({"a": 3, "b": 9}, "part", ["a", "b"], 90))

    def test_mois_evolution_et_prudence(self):
        for j, v in ((6, 5), (13, 6), (20, 5)):
            self.ajoute(f"2027-01-{j:02d}", ball_recoveries=v)
        self.ajoute("2027-02-03", ball_recoveries=12)
        r = {s["nom"]: s for s in F.mois(self.c, "J07", "2027-02", sortie=self.r / "s")["suivi"]}
        self.assertEqual(r["Récupérations"]["etat"], "trop tôt pour comparer")
        for j, v in ((10, 11), (17, 12)):
            self.ajoute(f"2027-02-{j:02d}", ball_recoveries=v)
        self.ajoute("2027-02-24", minutes=30, ball_recoveries=30)
        self.ajoute("2027-02-25", regles={"x": 1}, ball_recoveries=1)
        # le dernier match du mois fixe les règles : les autres ne lui sont plus comparables
        self.assertEqual(len(F.lire_mois(self.c, "J07", "2027-02")[0]), 1)
        with self.c:
            self.c.execute("DELETE FROM matchs WHERE date='2027-02-25'")
        r = {s["nom"]: s for s in F.mois(self.c, "J07", "2027-02", sortie=self.r / "s")["suivi"]}
        self.assertEqual((r["Récupérations"]["etat"], r["Récupérations"]["nb"]), ("en hausse", 3))
        self.assertEqual(r["Actions et réceptions"]["etat"], "stable")
        self.assertIn("moins de 45 minutes", (self.r / "s/mois-2027-02.html").read_text(encoding="utf-8"))

    def test_mois_sans_match(self):
        self.ajoute("2027-01-10")
        with self.assertRaises(B.Erreur):
            F.mois(self.c, "J07", "2027-02", sortie=self.r / "s")

    def test_textes_controles(self):
        f = self.r / "t.json"
        f.write_text(json.dumps({"nous:7": {"essentiel": ["Vu en [E9]"]}}), encoding="utf-8")
        self.assertTrue(F.textes(f, "nous:7", {"E9"}))
        with self.assertRaises(B.Erreur):
            F.textes(f, "nous:7", {"E1"})
        f.write_text(json.dumps({"note": 8}), encoding="utf-8")
        with self.assertRaises(B.Erreur):
            F.textes(f)


if __name__ == "__main__":
    unittest.main()
