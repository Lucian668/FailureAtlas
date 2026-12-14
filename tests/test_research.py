import copy
import json
import unittest
from failureatlas.research import DEFAULTS, proposal, run, verify, validate

class ResearchTest(unittest.TestCase):
    def test_default_replay(self):
        for t in DEFAULTS:
            with self.subTest(t=t):
                p=proposal(t); r=run(p)
                self.assertTrue(verify(r)); self.assertEqual(r['status'],'awaiting-human-review')
                self.assertEqual(r['proposal'],p)
    def test_boundary_budget(self):
        r=run(proposal('boundary-budget'))
        self.assertEqual([x['areas']['unknown'] for x in r['runs']],[15872,3728,902,466])
        self.assertEqual(r['runs'][-1]['denominator'],65536)
    def test_counterexample_negative_result(self):
        r=run(proposal('counterexample-budget'))
        self.assertEqual([x['evidence']['status'] for x in r['runs']],['budget','budget','budget','found'])
        self.assertEqual(r['runs'][-1]['evidence']['witness']['n'],6)
        p=proposal('counterexample-budget');p['settings']['max_n']=2;p['values']=[100,200]
        r=run(p);self.assertEqual([x['evidence']['status'] for x in r['runs']],['exhausted']*2)
    def test_comparison(self):
        r=run(proposal('comparison-tolerance'))
        self.assertEqual(r['runs'][1]['summary']['rk4']['reliable'],3684)
        self.assertEqual(r['runs'][1]['counts']['onlyB'],331)
    def test_tampering(self):
        r=run(proposal('boundary-budget'))
        for k,v in [('status','approved'),('scope','universal'),('checks',[]),('runs',[])]:
            s=copy.deepcopy(r);s[k]=v;self.assertFalse(verify(s))
        s=copy.deepcopy(r);s['runs'][0]['areas']['unknown']+=1;self.assertFalse(verify(s))
        self.assertFalse(verify(None))
    def test_reject_untrusted(self):
        for mut in [lambda p:p.update(code='print(1)'), lambda p:p.update(template='__proto__'),lambda p:p.update(values=[1,1]),lambda p:p.update(values=[True,2]),lambda p:p.update(values=[1,4098]),lambda p:p['settings'].update(depth=11),lambda p:p['settings'].update(source='evil.py'),lambda p:p.update(values=[1,2,3,4,5,6])]:
            p=proposal('boundary-budget');mut(p)
            with self.assertRaises(ValueError):validate(p)
    def test_alternatives(self):
        p=proposal('boundary-budget');p['settings']['model']='disk';p['values']=[1,5,65];self.assertTrue(verify(run(p)))
        p=proposal('counterexample-budget');p['settings']={'claim':'zero-product','max_n':2,'mode':'shrink'};p['values']=[10,20,100];self.assertTrue(verify(run(p)))
        p=proposal('comparison-tolerance');p['settings']={'a':'implicit','b':'midpoint','solve_cost':16};p['values']=[1,1000000];self.assertTrue(verify(run(p)))
