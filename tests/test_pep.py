import contextlib
import csv
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "outils"))
import pep  # noqa: E402

BASE = dict(id="O1", debut="0:05", fin="0:08", equipe="nous", joueurs="", phase="trans_def",
            comportement="contre-pressing", principe="", zone="", fait="Trois joueurs avancent vers le porteur",
            interpretation="", visibilite="complete", decision="adaptee", resultat="echoue",
            statut="hypothese", valide_par="")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def ecrire(self, *modifs):
        with (self.d / "observations.csv").open("w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, pep.CHAMPS)
            w.writeheader()
            for m in modifs:
                w.writerow({**BASE, **m})

    def pep(self, *args):
        o, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
            code = pep.main([str(a) for a in args])
        return code, o.getvalue() + e.getvalue()


class Donnees(Base):
    def test_temps(self):
        self.assertEqual(pep.secondes("1:02:03"), 3723)
        self.assertEqual(pep.secondes("75:10"), 4510)
        for faux in ("1:75", "abc", "", "-3"):
            with self.assertRaises(pep.Erreur):
                pep.secondes(faux)

    def test_regles_refusees(self):
        cas = [({"statut": "valide"}, "sans nom"),
               ({"visibilite": "insuffisante", "decision": "", "interpretation": "x"}, "interprétation"),
               ({"visibilite": "insuffisante"}, "décision jugée"),
               ({"fin": "0:05"}, "fin avant"), ({"phase": "attaque"}, "phase="),
               ({"fait": ""}, "fait vide")]
        for modif, message in cas:
            with self.subTest(modif):
                self.ecrire(modif)
                code, texte = self.pep("verifier", self.d)
                self.assertEqual(code, 1)
                self.assertIn(message, texte)
        self.ecrire({}, {})
        self.assertIn("en double", self.pep("verifier", self.d)[1])

    def test_comptage_exclut_rejets_et_non_visibles(self):
        self.ecrire({}, {"id": "O2", "decision": "inadaptee", "resultat": "reussi"},
                    {"id": "O3", "statut": "rejete"},
                    {"id": "O4", "visibilite": "insuffisante", "decision": "non_jugeable"})
        code, texte = self.pep("compter", self.d)
        self.assertEqual(code, 0)
        self.assertIn("2 observations exploitables", texte)
        self.assertIn("| 2 | 1 | 0 | 1 / 2 | O1, O2 |", texte)

    def test_rapport(self):
        self.ecrire({}, {"id": "O2", "debut": "0:10", "fin": "0:12", "statut": "rejete"})
        r = self.d / "r.md"
        r.write_text("Contre-pressing [O1] à 0:06.")
        self.assertEqual(self.pep("rapport", self.d, r)[0], 0)
        for texte, attendu in [("Vu [O9]", "absent"), ("Vu [O2]", "rejeté"), ("Vu [O1] à 3:00", "sans observation"),
                               ("[O1]\n60 % de réussite", "pourcentage"), ("Bon match", "aucune preuve")]:
            with self.subTest(texte):
                r.write_text(texte)
                code, sortie = self.pep("rapport", self.d, r)
                self.assertEqual(code, 1)
                self.assertIn(attendu, sortie)


class Video(Base):
    def setUp(self):
        super().setUp()
        self.v = self.d / "v.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=320x180:r=25:d=20",
                        "-pix_fmt", "yuv420p", str(self.v)], check=True)

    def test_planche_playlist_bornes(self):
        code, s = self.pep("planche", self.v, "--debut", "4", "--fin", "18", "--pas", "2",
                           "--colonnes", 2, "--lignes", 2, "--sortie", self.d / "p")
        self.assertEqual(code, 0, s)
        self.assertEqual(len(list((self.d / "p").glob("*.jpg"))), 2)
        self.ecrire({}, {"id": "O2", "debut": "0:12", "fin": "0:14"})
        code, s = self.pep("playlist", self.d, self.v, "--nom", "test", "--ids", "O2,O1", "--marge", "1")
        self.assertEqual(code, 0, s)
        duree = pep.infos_video(self.d / "playlists/test/montage.mp4")["duree_s"]
        self.assertAlmostEqual(duree, 9, delta=0.3)
        self.ecrire({"fin": "0:40"})
        self.assertIn("dépasse la vidéo", self.pep("verifier", self.d, "--video", self.v)[1])

    def test_image_correspond_a_l_horodatage(self):
        """Vidéo dont la luminosité vaut 20 + 10 x secondes : chaque case doit montrer son instant."""
        v = self.d / "lum.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=320x180:r=25:d=20",
                        "-vf", "geq=lum='20+10*floor(T+0.001)':cb=128:cr=128", "-pix_fmt", "yuv420p",
                        "-color_range", "tv", str(v)], check=True)
        for pas, attendus in ((2, [4, 6, 8, 10]), (3, [4, 7, 10, 13]), (0.5, [4, 4, 5, 5])):
            with self.subTest(pas=pas):
                sortie = self.d / f"l{pas}"
                fin = 4 + 4 * pas
                code, s = self.pep("planche", v, "--debut", 4, "--fin", fin, "--pas", pas,
                                   "--colonnes", 4, "--largeur", 320, "--sortie", sortie)
                self.assertEqual(code, 0, s)
                image = next(sortie.glob("*.jpg"))
                vus = []
                for n in range(4):
                    brut = subprocess.run(
                        ["ffmpeg", "-v", "error", "-i", str(image), "-vf",
                         f"scale=out_range=tv,format=yuv420p,crop=100:50:{n * 324 + 150}:100,format=gray,scale=1:1:in_range=full:out_range=full",
                         "-f", "rawvideo", "-pix_fmt", "gray", "-"], check=True, capture_output=True).stdout
                    vus.append(brut[0])
                ecarts = [round((x - vus[0]) / (10 * 255 / 219)) for x in vus]
                self.assertEqual(ecarts, [t - 4 for t in attendus], vus)


if __name__ == "__main__":
    unittest.main()
