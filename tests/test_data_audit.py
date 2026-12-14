import copy
import json
import unittest
from pathlib import Path
from failureatlas.data_audit import replay

FIXTURE=Path(__file__).resolve().parents[1]/'examples/data/synthetic-audit.json'

class DataAuditTests(unittest.TestCase):
    def setUp(self): self.r=json.loads(FIXTURE.read_text())
    def test_frozen_statistics(self):
        r=replay(self.r)
        self.assertTrue(r['verified']); self.assertEqual(r['counts']['validation'],240)
    def test_modified_validation_statistic(self):
        self.r['result']['groups'][0]['validation']['mae']=0
        with self.assertRaises(ValueError): replay(self.r)
    def test_modified_discovery_score(self):
        self.r['result']['groups'][0]['score']+=1
        with self.assertRaises(ValueError): replay(self.r)
    def test_modified_partition(self):
        self.r['text']=self.r['text'].replace('validation,','discovery,',1)
        with self.assertRaises(ValueError): replay(self.r)
