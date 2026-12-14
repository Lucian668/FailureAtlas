import json
import subprocess
import unittest
from pathlib import Path
from failureatlas import counterexamples as C

ROOT = Path(__file__).resolve().parents[1]


class CounterexampleTest(unittest.TestCase):
    def test_disconnected_minimum(self):
        r=C.search('degree-connected',6)
        self.assertTrue(r['minimal'])
        self.assertEqual(C.complexity(r['witness']),[6,6])
        self.assertEqual(r['verification']['facts']['degrees'],[2]*6)
        self.assertFalse(r['verification']['facts']['connected'])
        small=C.search('degree-connected',5)
        self.assertEqual((small['status'],small['searched']),('exhausted',1099))

    def test_eulerian_not_hamiltonian(self):
        r=C.search('even-hamiltonian',6)
        self.assertTrue(r['minimal'])
        self.assertEqual(C.complexity(r['witness']),[5,6])
        facts=r['verification']['facts']
        self.assertEqual(sorted(facts['degrees']),[2,2,2,2,4])
        self.assertTrue(facts['connected'])
        self.assertFalse(facts['hamiltonian'])
        self.assertEqual(C.search('even-hamiltonian',4)['status'],'exhausted')
        self.assertTrue(C.graph_facts(3,[[0,1],[1,2],[0,2]])['hamiltonian'])
        # Independent analytic witness: two triangles sharing one vertex.
        self.assertTrue(C.evaluate('even-hamiltonian',{'n':5,'edges':[[0,1],[1,2],[0,2],[0,3],[3,4],[0,4]]})['counterexample'])

    def test_matrix_minimum_and_explicit_product(self):
        r=C.search('zero-product',2)
        self.assertEqual(C.complexity(r['witness']),[2,2])
        self.assertTrue(r['minimal'])
        self.assertEqual(r['verification']['facts']['ab'],[0]*4)
        self.assertTrue(any(r['verification']['facts']['ba']))
        self.assertEqual(C.search('zero-product',1)['searched'],9)
        witness={'n':2,'a':[1,0,0,0],'b':[0,0,1,0]}
        self.assertEqual(C.evaluate('zero-product',witness)['facts'],{'ab':[0,0,0,0],'ba':[0,0,1,0]})

    def test_shrink_preserves_predicate_and_budget(self):
        r=C.search('zero-product',2,mode='shrink')
        self.assertFalse(r['minimal'])
        self.assertTrue(r['locally_irreducible'])
        self.assertEqual([C.complexity(o)[1] for o in r['trace']],[8,6,4,2])
        for o in r['trace']:self.assertTrue(C.evaluate('zero-product',o)['counterexample'])
        self.assertTrue(all(not C.evaluate('zero-product',o)['counterexample'] for o in C.reductions(r['witness'])))
        partial=C.search('zero-product',2,15,'shrink')
        self.assertEqual(partial['status'],'found')
        self.assertFalse(partial['locally_irreducible'])
        self.assertEqual(partial['searched']+partial['shrink_trials'],15)

    def test_budget_and_invalid_inputs(self):
        for c in C.CLAIMS:
            r=C.search(c,2,1)
            self.assertEqual((r['status'],r['searched'],r['witness']),('budget',1,None))
        self.assertEqual(C.search('degree-connected',1,1)['status'],'exhausted')
        for args in [('bad',2,1),('zero-product',3,1),('degree-connected',True,1),('degree-connected',2,0)]:
            with self.assertRaises(ValueError):C.search(*args)
        for o in [{'n':2,'edges':[[0,0]]},{'n':2,'edges':[[0,1],[0,1]]},{'n':2,'edges':[[0,2]]}]:
            with self.assertRaises(ValueError):C.evaluate('degree-connected',o)
        with self.assertRaises(ValueError):C.evaluate('zero-product',{'n':2,'a':[2]*4,'b':[0]*4})

    def test_report_replay(self):
        r=C.search('zero-product',2,mode='shrink')
        self.assertTrue(C.verify_report(json.loads(json.dumps(r))))
        r['minimal']=True
        self.assertFalse(C.verify_report(r))
        r=C.search('degree-connected',2,1)
        r['searched']=True
        self.assertFalse(C.verify_report(r))
        self.assertFalse(C.verify_report({}))

    def test_python_javascript_parity(self):
        cases=[[c,2 if c=='zero-product' else 6,b,m] for c in C.CLAIMS for b in (1,15,100,40000) for m in ('minimum','shrink')]
        js="const M=require('./website/labs/counterexamples/model.js');console.log(JSON.stringify(JSON.parse(process.argv[1]).map(x=>M.search(...x))))"
        actual=json.loads(subprocess.check_output(['node','-e',js,json.dumps(cases)],cwd=ROOT,text=True))
        self.assertEqual(actual,[C.search(*x) for x in cases])
