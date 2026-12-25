import contextlib
import io
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "outils"))
import schema as diagram  # noqa: E402
import seances as training  # noqa: E402

class CoachTests(unittest.TestCase):
    def setUp(self):
        self.s=training.read_json(ROOT/'modeles/seances/session-demo.json')
        self.d=diagram.read(ROOT/'modeles/seances/diagram-b1.json')
        self.temp=tempfile.TemporaryDirectory()
        self.c=training.connect(Path(self.temp.name)/'coach.sqlite')
    def tearDown(self):
        self.c.close(); self.temp.cleanup()
    def test_time_and_format(self):
        r=training.validate(self.s)
        self.assertEqual(r['planned_minutes'],90)
        self.assertEqual(r['active_by_format']['situation'],42)
        self.assertEqual(r['active_by_format']['jeu'],30)
    def test_wrong_players(self):
        self.s['blocks'][0]['groups'][0]['field']=8
        with self.assertRaises(ValueError):training.validate(self.s)
    def test_wrong_duration(self):
        self.s['planned_minutes']=89
        with self.assertRaises(ValueError):training.validate(self.s)
    def test_completed_requires_actual(self):
        self.s['status']='completed';self.s['approval']='Approved'
        with self.assertRaises(ValueError):training.validate(self.s)
    def test_version_history(self):
        training.save(self.c,self.s)
        with self.assertRaises(ValueError):training.save(self.c,self.s)
        self.s['status']='validated';self.s['approval']='Fictif, test'
        self.assertEqual(training.save(self.c,self.s)['version'],2)
        self.assertEqual(training.show(self.c,self.s['id'],1)['session']['status'],'draft')
        self.assertEqual(len(training.history(self.c,'pression')),1)
        self.assertEqual(training.history(self.c,status='completed'),[])
        self.s['status']='completed';self.s['actual']={'date':'2026-01-01','field_players':17,'goalkeepers':2,'minutes':85,'blocks_done':['B1','B2','B3'],'observations':'fictif','adaptations':'fictif','next_priority':'fictif'}
        self.assertEqual(training.save(self.c,self.s)['version'],3)
        self.assertEqual(training.history(self.c,status='completed')[0]['actual']['minutes'],85)
    def test_separate_demo_real(self):
        training.save(self.c,self.s)
        self.s['mode']='real';self.s['id']='OTHER'
        with self.assertRaises(ValueError):training.save(self.c,self.s)
    def test_demo_refusee_dans_la_base_reelle(self):
        db=Path(self.temp.name)/"reelle.sqlite3"
        with mock.patch.object(training,"DB",db), mock.patch.object(sys,"argv",["x","--db",str(db),"save",str(ROOT/"modeles/seances/session-demo.json")]), contextlib.redirect_stderr(io.StringIO()) as e:
            self.assertEqual(training.main(),1)
        self.assertIn("démo",e.getvalue())
        self.assertFalse(db.exists())
    def test_schemas_des_blocs(self):
        for b in self.s["blocks"]:
            d=diagram.read(ROOT/b["diagram"])
            ET.fromstring(diagram.render(d))
    def test_diagram_xml(self):
        self.assertGreater(diagram.validate(self.d)['objects'],5)
        ET.fromstring(diagram.render(self.d))
    def test_legende_sans_joker_absent(self):
        self.assertIn(">Joker<",diagram.render(self.d))
        self.d["objects"]=[o for o in self.d["objects"] if o["kind"]!="joker"]
        self.assertNotIn(">Joker<",diagram.render(self.d))
    def test_legende_avec_noms_des_equipes(self):
        self.d["equipes"]={"red":"Rouges","white":"Blancs"}
        r=diagram.render(self.d);ET.fromstring(r)
        self.assertIn(">Rouges<",r);self.assertNotIn("Équipe A",r)
    def test_diagram_bad_coordinate(self):
        self.d['objects'][0]['at']=[101,0]
        with self.assertRaises(ValueError):diagram.validate(self.d)
if __name__=='__main__':unittest.main()
