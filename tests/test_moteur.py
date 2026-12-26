import sys
import unittest
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import moteur as M


class Moteur(unittest.TestCase):
    def test_xg_a_du_sens(self):
        self.assertGreater(M.xg(99, 34), M.xg(88, 34))
        self.assertGreater(M.xg(94, 34), M.xg(94, 10))
        self.assertLess(M.xg(80, 34), .1)
        self.assertGreater(M.xg(94, 34, penalty=True), .7)

    def test_xg_avec_defenseurs(self):
        g = [104, 34]
        libre = M.xg(92, 34, defenseurs=np.array([[60., 10.]]), gardien=g)
        gene = M.xg(92, 34, defenseurs=np.array([[93., 34.], [95., 33.5], [96., 34.5]]), gardien=g)
        self.assertGreater(libre, gene)

    def test_points_attendus_contre_enumeration(self):
        a, b = [.3, .6], [.2, .5, .1]
        pts = 0
        for r in product((0, 1), repeat=5):
            p = np.prod([q if v else 1 - q for q, v in zip(a + b, r)])
            d = sum(r[:2]) - sum(r[2:])
            pts += p * (3 if d > 0 else 1 if d == 0 else 0)
        self.assertAlmostEqual(M.points_attendus(a, b)["xpts"], pts, 9)

    def test_xt_monte_vers_le_but_et_solution_exacte(self):
        self.assertGreater(M.xt(100, 34), M.xt(60, 34))
        # deux zones : A bouge toujours vers B, B tire toujours et marque 1 fois sur 4
        v = np.ravel(M.resoudre_xt(np.array([0., 1.]), np.array([0., .25]), np.array([1., 0.]), np.array([[0., 1.], [0., 0.]])))
        np.testing.assert_allclose(v, [.25, .25])

    def test_progressif(self):
        self.assertTrue(M.progressif([20, 34], [51, 34]))
        self.assertFalse(M.progressif([20, 34], [45, 34]))
        self.assertTrue(M.progressif([70, 34], [81, 34]))
        self.assertFalse(M.progressif([70, 34], [78, 34]))

    def test_lignes_packing(self):
        adv = np.array([[80, 10], [81, 25], [80, 43], [81, 58], [68, 15], [67, 34], [68, 53], [57, 24], [56, 34], [57, 44]], float)
        g = M.lignes(adv[:, 0])
        self.assertEqual(sorted(map(len, g["groupes"])), [3, 3, 4])
        self.assertEqual(M.elimines(np.array([50., 34.]), np.array([62., 34.]), adv), 3)
        self.assertEqual(M.lignes_cassees(np.array([50., 30.]), np.array([62., 30.]), adv), 1)
        self.assertEqual(M.lignes_cassees(np.array([50., 30.]), np.array([40., 30.]), adv), 0)

    def test_structure(self):
        P = np.array([[10, 10], [10, 50], [40, 10], [40, 50], [25, 20], [25, 30], [25, 40], [20, 30], [30, 30], [25, 25]], float)
        s = M.structure(P)
        self.assertAlmostEqual(s["largeur"], 40)
        self.assertAlmostEqual(s["profondeur"], 30)
        self.assertAlmostEqual(s["surface"], 1200)

    def test_voronoi_et_controle(self):
        a, _ = M.voronoi(np.array([[26.25, 34.], [78.75, 34.]]))
        self.assertAlmostEqual(a[0], a[1], delta=70)  # une colonne de la grille est à égale distance
        self.assertAlmostEqual(a.sum(), 105 * 68, delta=1)
        A, B = np.array([[26.25, 34.]]), np.array([[78.75, 34.]])
        c, ca, cb = M.controle(A, np.zeros((1, 2)), B, np.zeros((1, 2)))
        self.assertAlmostEqual(float(c.mean()), .5, delta=.02)
        G = M.mailles()
        self.assertGreater(c[np.argmin(np.hypot(*(G - A[0]).T))], .9)

    def test_reseau(self):
        W = np.array([[0, 2, 0], [0, 0, 2], [2, 0, 0]], float)
        r = M.reseau(W)
        self.assertAlmostEqual(r["densite"], .5)
        self.assertAlmostEqual(r["reciprocite"], 0)
        self.assertAlmostEqual(r["triangles_equipe"], 1)
        np.testing.assert_allclose(r["pagerank"], [1 / 3] * 3, atol=1e-6)

    def test_physique(self):
        t = np.arange(0, 60, .1)
        xy = np.stack([t * 2, np.full(len(t), 30.)], 1)
        f = M.physique([(t, xy)])
        self.assertAlmostEqual(f["distance"], 119.8, delta=1)
        self.assertAlmostEqual(f["vmax"], 7.2, delta=.05)
        self.assertEqual(len(f["sprints"]), 0)

    def test_pointes(self):
        t = np.arange(0, 700, .5)
        d = np.where((t > 300) & (t <= 360), 2., 1.)
        self.assertAlmostEqual(M.pointe([(t, d)], 60), 240, delta=5)
        for w in (180, 300, 600):
            self.assertAlmostEqual(M.pointe([(t, d)], w), 120 + 120 * 60 / w, delta=5)
        self.assertIsNone(M.pointe([(t, d)], 900))

    def test_valeur_action(self):
        a, b = np.array([60., 34.]), np.array([90., 34.])
        self.assertGreater(M.valeur_action(a, b, reussie=True), 0)
        self.assertLess(M.valeur_action(a, b, reussie=False), 0)

    def test_groupes_et_similarite(self):
        g = np.random.default_rng(0)
        F = np.concatenate([g.normal(0, .2, (10, 2)), g.normal(5, .2, (10, 2))])
        q, _, s = M.kmoyennes(F, 2)
        self.assertEqual({len(set(q[:10])), len(set(q[10:]))}, {1})
        self.assertGreater(s, .8)
        with self.assertRaises(ValueError):
            M.similarite(F[:5], 0)
        with self.assertRaises(ValueError):
            M.similarite(F, 0, [100] * 20)

    def test_modele_absent_n_est_jamais_simule(self):
        with self.assertRaises(M.ModeleAbsent):
            M.predire("epv_complet", [[0]])

    def test_modeles_documentes(self):
        import json
        for f in (Path(M.__file__).parent.parent / "modeles/appris").glob("*.json"):
            m = json.loads(f.read_text(encoding="utf-8"))
            for k in ("version", "source", "evaluation"):
                self.assertTrue(m.get(k), f"{f.name} : {k}")


if __name__ == "__main__":
    unittest.main()
