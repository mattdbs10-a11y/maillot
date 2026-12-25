import json, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "outils"))
try:
    import cv2, numpy as np
    import habillage as hb
except (ImportError, SystemExit):
    hb = None

N, IW, IH = 50, 1280, 720


@unittest.skipIf(hb is None, "opencv, numpy ou pillow absent")
class Habillage(unittest.TestCase):
    """Terrain et joueurs fabriqués : les vraies positions sont connues, le suivi est mesuré contre elles."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name)
        rng = np.random.default_rng(1)
        E = 12  # px par mètre
        g = np.zeros((90 * E, 125 * E, 3), np.uint8)
        g[:] = (45, 105, 50)
        # le décor autour du terrain donne ses repères fixes à la caméra
        for _ in range(2500):
            x, y = rng.integers(0, 125 * E), rng.integers(0, 90 * E)
            if not (9 * E < x < 116 * E and 9 * E < y < 80 * E):
                cv2.rectangle(g, (int(x), int(y)), (int(x + rng.integers(4, 22)), int(y + rng.integers(4, 22))), [int(v) for v in rng.integers(0, 255, 3)], -1)
        m = lambda x, y: (int((x + 10) * E), int((y + 10) * E))
        cv2.rectangle(g, m(0, 0), m(105, 68), (240, 240, 240), 2)
        cv2.line(g, m(52.5, 0), m(52.5, 68), (240, 240, 240), 2)
        cv2.circle(g, m(52.5, 34), int(9.15 * E), (240, 240, 240), 2)
        cls.depart = {"A1": (45, 50), "A2": (60, 40), "A3": (50, 25), "B1": (42, 40), "B2": (55, 55), "B3": (62, 22)}
        vit = {"A1": (3, -2), "A2": (-4, 1), "A3": (2, 3), "B1": (4, 2), "B2": (-2, -3), "B3": (-3, 2)}
        cls.vrai, cls.mat = [], []
        v = cv2.VideoWriter(str(cls.base / "v.avi"), cv2.VideoWriter_fourcc(*"MJPG"), 25, (IW, IH))
        for i in range(N):
            dx = i * 2.0
            M = cv2.getPerspectiveTransform(np.float32([(20, 0), (85, 0), (75, 68), (30, 68)]),
                                            np.float32([(150 - dx, 180), (1130 - dx, 180), (1250 - dx, 690), (30 - dx, 690)]))
            f = cv2.warpPerspective(g, M @ np.array([[1 / E, 0, -10], [0, 1 / E, -10], [0, 0, 1]]), (IW, IH), borderValue=(90, 90, 90))
            pos = {k: np.array(p) + np.array(vit[k]) * i / 25 for k, p in cls.depart.items()}
            for k, p in sorted(pos.items(), key=lambda z: z[1][1]):
                (x, y), h = hb.ap(M, [p])[0], hb.taille(M, np.array([p]))[0]
                r = lambda a, b, c, d, col: cv2.rectangle(f, (int(x + a * h), int(y - b * h)), (int(x + c * h), int(y - d * h)), col, -1)
                r(-.1, .45, .1, 0, (40, 30, 30))
                r(-.17, .85, .17, .42, (40, 40, 210) if k[0] == "A" else (235, 235, 235))
            v.write(f)
            cls.vrai.append(pos)
            cls.mat.append(M)
        v.release()
        cls.d = cls.base / "action"
        assert hb.main(["preparer", str(cls.base / "v.avi"), str(cls.d), "--debut", "0", "--fin", "2", "--ancre", "1"]) == 0
        r = json.loads((cls.d / "reglage.json").read_text())
        M = cls.mat[25]
        mond = [(52.5, 0), (52.5, 68), (52.5, 24.85), (52.5, 43.15), (43.35, 34), (61.65, 34)]
        r["reperes"] = [[*map(float, hb.ap(M, [p])[0]), *p] for p in mond]
        r["joueurs"] = [{"id": k, "equipe": k[0], "pied": list(map(float, hb.ap(M, [p])[0])), "nom": k} for k, p in cls.vrai[25].items()]
        r["passages"] = [{"titre": "Test", "vitesse": 1, "debut": .8, "fin": 1.2, "arrets": [{"t": 1, "duree": .2}],
                          "effets": [{"type": "bloc", "equipe": "A"}, {"type": "phare", "joueurs": ["B1"]}, {"type": "demi_espaces"},
                                     {"type": "relier", "joueurs": ["B1", "B2", "B3"]}, {"type": "trace", "joueurs": ["A1"]},
                                     {"type": "fleche", "de": "A1", "vers": [50, 30]}, {"type": "zoom", "joueurs": ["A1"]}]}]
        cls.r = r
        cls.ecrire(r)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def ecrire(cls, r):
        (cls.d / "reglage.json").write_text(json.dumps(r))

    def tearDown(self):
        self.ecrire(self.r)

    def test_suivi_puis_rendu(self):
        s = hb.suivre(self.d, self.r)
        for j, k in enumerate(s["ids"]):
            e = max(np.hypot(*(s["T"][i, j] - self.vrai[i][k])) for i in range(s["n"]))
            self.assertLess(e, 1.0, f"{k} : {e:.2f} m d'écart")
        self.assertEqual(s["alertes"], [])
        sortie = self.base / "o.mp4"
        self.assertEqual(hb.main(["rendre", str(self.d), str(sortie)]), 1, "rendu sans contrôle visuel : à refuser")
        r = json.loads(json.dumps(self.r))
        r["joueurs"][0]["pied"][0] += 3
        self.ecrire(r)
        self.assertEqual(hb.main(["rendre", str(self.d), str(sortie), "--controle-fait"]), 1, "réglage modifié : à refuser")
        self.ecrire(self.r)
        self.assertEqual(hb.main(["rendre", str(self.d), str(sortie), "--controle-fait"]), 0)
        t = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(sortie)], capture_output=True, text=True).stdout
        self.assertAlmostEqual(float(t), .64, delta=.1)

    def test_joueur_disparu_est_signale(self):
        r = json.loads(json.dumps(self.r))
        im = self.d / "images"
        garde = {}
        try:
            for i in range(32, 50):  # A1 effacé : le suivi doit le dire, pas inventer
                f = im / f"{i + 1:05d}.jpg"
                garde[f] = f.read_bytes()
                g = cv2.imread(str(f))
                x, y = hb.ap(self.mat[i], [self.vrai[i]["A1"]])[0]
                cv2.rectangle(g, (int(x - 40), int(y - 90)), (int(x + 40), int(y + 8)), (45, 105, 50), -1)
                cv2.imwrite(str(f), g)
            s = hb.suivre(self.d, r)
        finally:
            for f, b in garde.items():
                f.write_bytes(b)
        self.assertIn("A1", [a[0] for a in s["alertes"]])

    def test_repere_faux_refuse(self):
        r = json.loads(json.dumps(self.r))
        r["reperes"][2][0] += 150
        with self.assertRaises(hb.Erreur):
            hb.suivre(self.d, r)

    def test_reglage_incoherent(self):
        for champ, val in (("titre", ""), ("effets", [{"type": "laser"}]), ("effets", [{"type": "phare", "joueurs": ["Z9"]}]), ("fin", 99), ("vitesse", 0)):
            r = json.loads(json.dumps(self.r))
            r["passages"][0][champ] = val
            with self.assertRaises(hb.Erreur, msg=champ):
                hb.valider(r, effets=True)


if __name__ == "__main__":
    unittest.main()
