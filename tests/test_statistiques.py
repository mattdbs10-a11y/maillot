import csv, json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "outils"))
try:
    import numpy as np
    import statistiques as st
except (ImportError, SystemExit):
    st = None


@unittest.skipIf(st is None, "numpy ou pillow absent")
class Statistiques(unittest.TestCase):
    """Un petit match inventé dont toutes les réponses sont connues d'avance."""

    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)
        (self.d / "match.json").write_text(json.dumps({"titre": "Essai", "regles": {"passe_longue_m": 10}, "equipes": {"nous": {"nom": "A"}, "adverse": {"nom": "B"}},
            "periodes": [{"debut": 0, "fin": 50, "nous_attaque": "droite"}, {"debut": 50, "fin": 100, "nous_attaque": "gauche"}], "evenements_couverts": [[0, 100]]}))
        self.ev = [
            "E1,10,11,nous,6,passe,reussi,8,,30,30,45,30,complete,",      # 15 m vers l'avant
            "E2,12,13,nous,8,passe,reussi,6,,45,30,40,30,complete,",      # 5 m vers l'arrière
            "E3,14,15,nous,6,passe,rate,,,40,30,41,38,complete,",         # 8 m, latérale
            "E4,60,61,nous,6,passe,reussi,8,,60,30,40,30,complete,",      # sens inversé : 20 m vers l'avant
            "E5,20,20,nous,6,duel,gagne,,4,50,30,,,complete,",
            "E6,21,21,adverse,4,duel,gagne,,6,50,30,,,complete,",
            "E7,22,22,nous,6,duel,non_visible,,4,50,30,,,partielle,",
            "E8,16,16,adverse,4,recuperation,,,,41,38,,,complete,",       # B défend le but de droite : 64 m
            "E9,30,31,nous,9,tir,cadre,,,95,34,105,34,complete,",
            "E10,32,33,nous,9,tir,non_cadre,,,95,34,,,complete,"]
        self.po = ["0,30,nous", "30,40,aucune", "40,60,adverse"]
        self.pos = [f"{t / 10},nous,6,{20 + .8 * t:.2f},10" for t in range(0, 41)] + [f"{t / 10},nous,6,52,10" for t in range(60, 121)]

    def tearDown(self):
        self.t.cleanup()

    def calc(self):
        for f, c, l in (("evenements", st.EV, self.ev), ("possessions", st.PO, self.po), ("positions", st.PS, self.pos)):
            (self.d / f"{f}.csv").write_text("\n".join([",".join(c)] + l) + "\n")
        return st.calculer(self.d)[-1]

    def test_actions(self):
        s = self.calc()["equipes"]["nous"]
        self.assertEqual((s["passes"], s["passes_reussies"]["n"], s["passes_longues"], s["passes_courtes"]), (4, 3, 2, 2))
        self.assertEqual((s["passes_avant"], s["passes_arriere"], s["passes_laterales"]), (2, 1, 1))
        self.assertEqual((s["tirs"], s["tirs_cadres"], s["tirs_non_cadres"]), (2, 1, 1))
        self.assertIsNone(s["passes_reussies"]["pct"])  # 4 cas : pas de pourcentage
        self.assertEqual(s["possession"]["pct"], 60)

    def test_rapport_complet_et_action_inconnue_refusee(self):
        self.calc()
        st.main(["calculer", str(self.d)])
        (self.d / "textes.json").write_text(json.dumps({"essentiel": ["Tir cadré [E9]."]}))
        self.assertEqual(st.main(["rapport", str(self.d)]), 0)
        h = (self.d / "rapport.html").read_text()
        for x in ("Tir cadré [E9].", "Fiches individuelles", "non mesurable"):
            self.assertIn(x, h)
        (self.d / "textes.json").write_text(json.dumps({"essentiel": ["Inventé [E99]."]}))
        self.assertEqual(st.main(["rapport", str(self.d)]), 1)

    def test_seuil_de_passe_longue_par_defaut(self):
        self.assertEqual(st.REGLES["passe_longue_m"], 25)

    def test_duels_et_hauteur_dans_les_deux_sens(self):
        S = self.calc()
        a, b = S["equipes"]["nous"], S["equipes"]["adverse"]
        self.assertEqual((a["duels"], a["duels_gagnes"]["n"], a["duels_gagnes"]["sur"]), (3, 1, 2))
        self.assertEqual((b["duels"], b["duels_gagnes"]["n"]), (3, 1))
        self.assertEqual(b["hauteur_recuperation"]["valeur"], 64)
        j = {(x["equipe"], x["joueur"]): x for x in S["joueurs"]}
        self.assertEqual((j["adverse", "4"]["duels"], j["adverse", "4"]["duels_gagnes"]["n"]), (3, 1))
        self.assertEqual(j["nous", "6"]["passes"], 3)

    def test_distance_sprint_et_trou_de_suivi(self):
        j = next(x for x in self.calc()["joueurs"] if x["equipe"] == "nous" and x["joueur"] == "6")
        self.assertAlmostEqual(j["distance_m"], 32, delta=2)  # 4 s à 8 m/s, puis immobile ; rien pendant le trou
        self.assertEqual(j["sprints"], 1)
        self.assertAlmostEqual(j["vitesse_max_kmh"], 28.8, delta=1)

    def test_tremblement_ne_cree_pas_de_distance(self):
        g = np.random.default_rng(1)
        a = np.column_stack([np.arange(0, 60, .08), 50 + g.normal(0, .12, 750), 30 + g.normal(0, .12, 750)])
        self.assertLess(st.course(a, st.REGLES)[0], 8)

    def test_saut_de_suivi_n_est_pas_une_course(self):
        a = np.column_stack([np.arange(0, 20, .08), np.where(np.arange(250) < 125, 50., 56.), np.full(250, 30.)])
        d, _, sprints, v = st.course(a, st.REGLES)
        self.assertLess(d, .5)
        self.assertEqual(sprints, 0)
        self.assertLess(v, 2)

    def test_absent_n_est_pas_zero(self):
        self.pos, self.po = [], []
        s = self.calc()["equipes"]["nous"]
        self.assertIsNone(s["possession"]["pct"])
        self.assertIsNone(s["distance_m"])
        self.assertIsNone(s["bloc"]["avec"]["valeur"])
        self.assertIn("non mesurable", st.txt(s, "distance_m", {"regles": st.REGLES}))

    def test_refus(self):
        bon = list(self.ev)
        for mauvais in ("E1,10,11,nous,6,passe,reussi,8,,30,30,45,30,complete,", "E20,10,11,nous,6,tir,reussi,,,30,30,,,complete,",
                        "E20,10,9,nous,6,passe,rate,,,30,30,,,complete,", "E20,200,201,nous,6,passe,rate,,,30,30,,,complete,", "E20,10,11,nous,6,passe,rate,,,130,30,,,complete,"):
            self.ev = bon + [mauvais]
            with self.assertRaises(st.Erreur, msg=mauvais):
                self.calc()
        self.ev, self.po = bon, ["0,30,nous", "20,40,adverse"]
        with self.assertRaises(st.Erreur):
            self.calc()

    def test_noms_courts(self):
        n = st.noms({"noms": {"nous:7": "Ana Test", "nous:8": "Bob Test", "nous:9": "Léo Essai", "nous:10": None}})
        self.assertEqual({k: v[1] for k, v in n.items()}, {"nous:7": "A. Test", "nous:8": "B. Test", "nous:9": "Essai"})
        self.assertEqual(st.nom_joueur({"joueur": "9", "identifie": True, "role": "", "nom": n["nous:9"][0]}), "Léo Essai (9)")

    def test_couleur_du_maillot(self):
        self.calc()
        f = self.d / "match.json"
        m = json.loads(f.read_text())
        m["equipes"]["nous"]["couleur"] = "#1f3a7a"
        f.write_text(json.dumps(m))
        self.assertEqual(st.main(["rapport", str(self.d)]), 0)
        self.assertIn("#1f3a7a", (self.d / "rapport.html").read_text())
        m["equipes"]["nous"]["couleur"] = "bleu"
        f.write_text(json.dumps(m))
        self.assertNotEqual(st.main(["rapport", str(self.d)]), 0)
        st.COUL.update(st.DEFAUT)

    def test_adversaire_sans_detail_individuel(self):
        self.ev += ["E11,34,35,nous,?,passe,rate,,,50,30,55,30,partielle,"]
        avant = self.calc()
        m = json.loads((self.d / "match.json").read_text())
        (self.d / "match.json").write_text(json.dumps({**m, "individuel": ["nous"]}))
        S = self.calc()
        self.assertEqual({(j["equipe"], j["joueur"]) for j in S["joueurs"]}, {("nous", "6"), ("nous", "8"), ("nous", "9")})
        self.assertEqual(S["equipes"], avant["equipes"])  # le collectif des deux équipes ne change pas
        (self.d / "match.json").write_text(json.dumps({**m, "individuel": "nous"}))
        with self.assertRaises(st.Erreur):
            self.calc()

    def test_rapport_refuse_une_action_inventee(self):
        self.calc()
        (self.d / "textes.json").write_text(json.dumps({"essentiel": ["Une passe [E99]"]}))
        self.assertEqual(st.main(["rapport", str(self.d)]), 1)


if __name__ == "__main__":
    unittest.main()
