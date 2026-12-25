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
            code="TRA_01", realise="oui", comportement="", principe="", zone="", fait="Trois joueurs avancent vers le porteur",
            interpretation="", visibilite="complete", decision="adaptee", resultat="echoue",
            statut="hypothese", valide_par="")


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)

    def ecrire(self, *modifs, dossier=None):
        with ((dossier or self.d) / "observations.csv").open("w", newline="", encoding="utf-8") as h:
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
               ({"phase": "org_off"}, "relève de trans_def"), ({"code": "XXX"}, "absent du dictionnaire"),
               ({"code": "LIBRE"}, "sans étiquette"), ({"realise": "peut-etre"}, "realise="),
               ({"fait": ""}, "fait vide")]
        for modif, message in cas:
            with self.subTest(modif):
                self.ecrire(modif)
                code, texte = self.pep("verifier", self.d)
                self.assertEqual(code, 1)
                self.assertIn(message, texte)
        self.ecrire({}, {})
        self.assertIn("en double", self.pep("verifier", self.d)[1])

    def test_ratio_seulement_dans_la_couverture(self):
        self.ecrire({}, {"id": "O2", "debut": "0:20", "fin": "0:22", "realise": "non", "decision": "inadaptee"},
                    {"id": "O3", "debut": "0:30", "fin": "0:32", "statut": "rejete"},
                    {"id": "O4", "debut": "0:33", "fin": "0:35", "realise": "non_visible",
                     "visibilite": "insuffisante", "decision": "non_jugeable"},
                    {"id": "O5", "debut": "5:00", "fin": "5:03"})
        code, texte = self.pep("compter", self.d)
        self.assertEqual(code, 0, texte)
        self.assertIn("| 2 | non mesurable | 1 |", texte)
        (self.d / "couverture.csv").write_text("code,equipe,debut,fin\nTRA_01,nous,0:00,1:00\n")
        texte = self.pep("compter", self.d)[1]
        self.assertIn("| 2 | 1 / 2 | 1 | 1 | 0 | 2 / 3 | O1, O5 ; O2 |", texte)

    def test_valider(self):
        self.ecrire({}, {"id": "O2"})
        self.assertEqual(self.pep("valider", self.d, "O1", "--par", " ")[0], 1)
        self.assertEqual(self.pep("valider", self.d, "O9", "--par", "Coach")[0], 1)
        self.assertEqual(self.pep("valider", self.d, "O1", "--par", "Coach")[0], 0)
        self.assertEqual(self.pep("valider", self.d, "O2", "--par", "Coach", "--rejeter")[0], 0)
        self.assertEqual([(o["statut"], o["valide_par"]) for o in pep.lire(self.d)],
                         [("valide", "Coach"), ("rejete", "Coach")])

    def test_gps_ne_melange_pas_les_seuils(self):
        f = self.d / "g.csv"
        f.write_text("joueur,date,seance,metrique,valeur,unite,seuil,appareil,duree_min\n"
                     "J1,,,sprints,10,nb,24 km/h,A,90\nJ2,,,sprints,6,nb,25.2 km/h,A,90\n"
                     "J3,,,sprints,8,nb,,A,90\nJ4,,,distance,,m,,A,90\nJ5,,,distance,9000,m,,A,\n")
        code, t = self.pep("gps", f)
        self.assertEqual(code, 0, t)
        self.assertIn("2 définitions différentes", t)
        self.assertIn("ligne 4 : seuil", t)
        self.assertIn("ligne 5 : valeur absente", t)
        self.assertIn("| distance | m | sans objet | A | 1 | 1 | 9000 | 9000 | 9000 | 0 / 1 |", t)

    def test_fiabilite(self):
        r, g = self.d / "ref", self.d / "agent"
        r.mkdir(), g.mkdir()
        self.ecrire({}, {"id": "O2", "debut": "1:00", "fin": "1:04"}, dossier=r)
        self.ecrire({"debut": "0:06"}, {"id": "O2", "debut": "0:07", "fin": "0:09"},
                    {"id": "O3", "debut": "2:00", "fin": "2:04"}, dossier=g)
        code, t = self.pep("fiabilite", r, g)
        self.assertEqual(code, 0, t)
        self.assertIn("| TOTAL | 1 | 2 | 1 | 1 / 3 | 1 / 2 |", t)
        self.assertIn("1.0 s", t)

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

    def test_memoire(self):
        (self.d / "fiches-direct.md").write_text(
            "# PRESSING\n\n## F01 Contre 4-3-3\nmots : pressing 433\n- A : un\n\n"
            "## F02 Sortie à trois\nmots : pressing 343 piston\n- A : deux\n\n# FIN\nhors fiche\n", encoding="utf-8")
        (self.d / "index.csv").write_text(
            "id,theme,adversaire,type,titre,vu,lien\nM001,pressing,343,video,Clip,non,http://x\n", encoding="utf-8")
        code, s = self.pep("memoire", "presser", "3-4-3", "--max", 1, "--dossier", self.d)
        self.assertEqual(code, 0, s)
        self.assertIn("F02", s)
        self.assertNotIn("F01", s)
        self.assertNotIn("hors fiche", s)
        self.assertIn("contenu non vérifié", s)
        self.assertIn("Aucune fiche", self.pep("memoire", "corner", "--dossier", self.d)[1])
        self.assertEqual(self.pep("memoire", "433", "--dossier", self.d / "absent")[0], 1)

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
