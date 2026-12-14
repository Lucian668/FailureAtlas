import copy,json,unittest
from pathlib import Path
from failureatlas.inference import verify,analyze
ROOT=Path(__file__).resolve().parents[1]/'examples/inference'
class BootstrapTests(unittest.TestCase):
    def test_replay(self):
        r=json.loads((ROOT/'demo-report.json').read_text());v=verify(r);self.assertTrue(v['verified']);self.assertAlmostEqual(v['effects'][0]['point'],338/240);self.assertEqual(v['effects'][2]['status'],'constant')
    def test_group_replay(self):
        r=json.loads((ROOT/'grouped-report.json').read_text());v=verify(r);self.assertEqual(v['totalUnits'],24);self.assertTrue(v['effects'][0]['lo']<v['effects'][0]['hi'])
    def test_tampered(self):
        r=json.loads((ROOT/'demo-report.json').read_text());r['result']['draws'][0][0]+=1
        with self.assertRaises(ValueError):verify(r)
    def test_no_group(self):
        r=json.loads((ROOT/'demo-report.json').read_text())
        with self.assertRaises(ValueError):analyze(r['source'],dict(r['result']['config'],unit='group'))
