import copy
import json
import unittest
from pathlib import Path
from failureatlas.correction import replay

class CorrectionTests(unittest.TestCase):
    def setUp(self):
        self.r=json.loads((Path(__file__).resolve().parents[1]/'examples/correction/demo-report.json').read_text())
    def test_replay(self):
        self.assertTrue(replay(self.r)['verified'])
        self.assertAlmostEqual(replay(self.r)['overall']['local'],2.8625)
    def test_tampered_offset(self):
        r=copy.deepcopy(self.r);r['plan']['localOffset']=-11
        with self.assertRaises(ValueError):replay(r)
    def test_tampered_test_row(self):
        r=copy.deepcopy(self.r);r['result']['rows'][0]['after']+=1
        with self.assertRaises(ValueError):replay(r)
    def test_group_overlap(self):
        r=copy.deepcopy(self.r);r['plan']['config']['group']='region';r['plan']['config']['features']=['temperature']
        with self.assertRaises(ValueError):replay(r)
