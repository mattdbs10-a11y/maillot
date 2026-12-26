import csv
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / "outils"), str(Path(__file__).resolve().parent)]
import analytique as A
import match_fictif
import metriques
import statistiques as st

POINTES = {"peak_3_minute_demands", "peak_5_minute_demands", "peak_10_minute_demands"}  # demandent un suivi long : vérifiées dans test_moteur


def echange(src, dst):
    """Le même match vu par l'autre équipe : tout doit s'échanger, rien ne doit changer."""
    shutil.copytree(src, dst)
    inv = {"nous": "adverse", "adverse": "nous"}
    m = json.loads((dst / "match.json").read_text(encoding="utf-8"))
    for p in m["periodes"]:
        p["nous_attaque"] = {"gauche": "droite", "droite": "gauche"}[p["nous_attaque"]]
    m["equipes"] = {k: m["equipes"][inv[k]] for k in inv}
    m["gardiens"] = [inv[g.split(":")[0]] + ":" + g.split(":")[1] for g in m["gardiens"]]
    m["minutes"] = {inv[g.split(":")[0]] + ":" + g.split(":")[1]: v for g, v in m["minutes"].items()}
    (dst / "match.json").write_text(json.dumps(m), encoding="utf-8")
    for f in ("evenements", "possessions", "positions", "qualificatifs", "moments"):
        with open(dst / f"{f}.csv", encoding="utf-8", newline="") as h:
            L = list(csv.reader(h))
        for l in L[1:]:
            for i, v in enumerate(l):
                l[i] = inv.get(v, {"1-0": "0-1"}.get(v, v) if f == "moments" else v)
        with open(dst / f"{f}.csv", "w", encoding="utf-8", newline="") as h:
            csv.writer(h).writerows(L)
    return dst


class Analytique(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.tmp = Path(tempfile.mkdtemp())
        c.d = match_fictif.creer(c.tmp / "a")
        c.x = A.Match(c.d).tout()
        c.v = {(o["cle"], o["equipe"], o["joueur"]): o for o in c.x.out}
        c.D = metriques.lire()

    @classmethod
    def tearDownClass(c):
        shutil.rmtree(c.tmp)

    def test_chaque_mesure_annoncee_sort_du_moteur(self):
        sorties = {}
        for o in self.x.out:
            sorties.setdefault(o["cle"], set()).add("joueur" if o["joueur"] else "équipe")
        for k, l in self.D.items():
            if l["type"] == "mesure" and l["statut"] == "calculé" and k not in POINTES:
                self.assertIn(k, sorties, f"{k} est annoncée « calculé » mais ne sort pas")
        self.assertFalse([k for k in sorties if self.D.get(k, {}).get("statut") != "calculé"])

    def test_vu_par_l_autre_equipe(self):
        y = A.Match(echange(self.d, self.tmp / "b")).tout()
        w = {(o["cle"], o["equipe"], o["joueur"]): o["valeur"] for o in y.out}
        inv = {"nous": "adverse", "adverse": "nous"}
        self.assertEqual({(c, inv[e], j) for c, e, j in w}, set(self.v))
        for (c, e, j), o in self.v.items():
            u = w[c, inv[e], j]
            if isinstance(u, str):
                if not any(q in o["valeur"] for q in ("nous", "adverse")):
                    self.assertEqual(sorted(u), sorted(o["valeur"]), c)
            else:
                self.assertAlmostEqual(u, o["valeur"], delta=max(.02 * abs(u), .02), msg=f"{c} {e} {j}")

    def test_adversaire_sans_detail_individuel(self):
        d = self.tmp / "individuel"
        shutil.copytree(self.d, d)
        m = json.loads((d / "match.json").read_text(encoding="utf-8"))
        (d / "match.json").write_text(json.dumps({**m, "individuel": ["nous"]}), encoding="utf-8")
        self.assertEqual(A.main(["calculer", str(d)]), 0)
        T = json.loads((d / "analytique.json").read_text(encoding="utf-8"))
        self.assertFalse([o for o in T["mesures"] + T["joueurs"] + T["decisions"] if o["joueur"] and o["equipe"] == "adverse"])
        self.assertEqual(set(T["reseau"]), {"nous"})
        vus = {(o["cle"], o["equipe"]) for o in T["mesures"] if not o["joueur"] and o["valeur"] is not None}
        self.assertEqual(vus, {(c, e) for c, e, j in self.v if not j})

    def test_accord_avec_les_statistiques(self):
        """Les deux outils comptent les mêmes passes, tirs et buts."""
        for e in st.EQ:
            P = [q for q in self.x.ev if q["equipe"] == e and q["type"] == "passe"]
            self.assertEqual(self.v["total_passes", e, ""]["valeur"], len(P))
            self.assertEqual(sum(self.v[c, e, ""]["valeur"] for c in ("shots_on_target", "shots_off_target", "blocked_shots")), self.v["total_shots", e, ""]["valeur"])
            self.assertEqual(sum(o["valeur"] for (c, q, j), o in self.v.items() if c == "total_passes" and q == e and j), len(P))

    def test_bornes(self):
        for (c, e, j), o in self.v.items():
            if self.D[c]["unite"] == "%" and isinstance(o["valeur"], (int, float)) and c != "physical_output_decline":
                self.assertTrue(0 <= o["valeur"] <= 100, (c, o["valeur"]))
            if self.D[c]["unite"] == "0 à 1" and isinstance(o["valeur"], (int, float)):
                self.assertTrue(-1e-6 <= o["valeur"] <= 1 + 1e-6, (c, o["valeur"]))
        self.assertAlmostEqual(self.v["pitch_control", "nous", ""]["valeur"] + self.v["pitch_control", "adverse", ""]["valeur"], 100, delta=.2)
        self.assertAlmostEqual(self.v["possession_percentage", "nous", ""]["valeur"] + self.v["possession_percentage", "adverse", ""]["valeur"], 100, delta=.2)

    def test_nature_et_modeles(self):
        for o in self.x.out:
            self.assertIn(o["nature"], ("annotee", "calculee", "estimee", "modele"))
        for c in ("pitch_control", "expected_goals_xg", "xpass", "xt_added", "vaep"):
            self.assertEqual(self.v[c, "nous", ""]["nature"], "modele")

    def test_sans_positions_rien_n_est_invente(self):
        d = self.tmp / "c"
        shutil.copytree(self.d, d)
        (d / "positions.csv").unlink()
        self.assertEqual(A.main(["calculer", str(d)]), 0)
        S = json.loads((d / "analytique.json").read_text(encoding="utf-8"))
        m = {(o["cle"], o["equipe"]): o for o in S["mesures"] if not o["joueur"]}
        for c in ("pitch_control", "team_width", "pressures", "total_distance"):
            self.assertIsNone(m[c, "nous"]["valeur"])
            self.assertEqual(m[c, "nous"]["nature"], "indisponible")
            self.assertIn("il manque", m[c, "nous"]["note"])
        self.assertIsNotNone(m["total_passes", "nous"]["valeur"])

    def test_mesure_annotee(self):
        d = self.tmp / "e"
        shutil.copytree(self.d, d)
        (d / "positions.csv").unlink()
        f = d / "mesures_annotees.csv"
        f.write_text("cle,equipe,joueur,valeur,n,note\ncounter_movements,nous,9,3,12,12:10 à 14:00\n", encoding="utf-8")
        self.assertEqual(A.main(["calculer", str(d)]), 0)
        self.assertTrue(any(o["cle"] == "counter_movements" and o["nature"] == "annotee" for o in json.loads((d / "analytique.json").read_text(encoding="utf-8"))["mesures"]))
        f.write_text("cle,equipe,joueur,valeur,n,note\npitch_control,nous,,60,,vu\n", encoding="utf-8")
        self.assertEqual(A.main(["calculer", str(d)]), 1)

    def test_qualificatif_inconnu(self):
        d = self.tmp / "f"
        shutil.copytree(self.d, d)
        (d / "qualificatifs.csv").write_text("id,cle,valeur\nE1,pression,peut-être\n", encoding="utf-8")
        self.assertEqual(A.main(["calculer", str(d)]), 1)

    def test_explorateur(self):
        import analytique_rendu as R
        R.rejeu(self.d, self.x)
        h = (self.d / "rejeu.html").read_text(encoding="utf-8")
        self.assertIn("explorer()", h)
        self.assertEqual({k for k, l in self.D.items() if l["type"] == "visualisation" and l["statut"] == "calculé"}, set(R.VUES))


if __name__ == "__main__":
    unittest.main()
