import unittest
from failureatlas.boundarynd import explore
from failureatlas.research import proposal, run, verify

class HighDimensionTest(unittest.TestCase):
    def test_bounds_and_monotonicity(self):
        for model in ('sphere','plane'):
            for d in (2,4,8):
                results=[explore(model,d,6,b) for b in (1,65,257,1025,4097)]
                for b,r in zip((1,65,257,1025,4097),results):
                    self.assertLessEqual(r['evaluations'],b)
                    self.assertEqual(sum(r['areas'].values()),r['denominator'])
                    self.assertTrue(all(isinstance(v,int) and v>=0 for v in r['areas'].values()))
                    if model=='plane':
                        self.assertLessEqual(r['areas']['reliable'],r['denominator']//2)
                        self.assertGreaterEqual(r['areas']['reliable']+r['areas']['unknown'],r['denominator']//2)
                for a,b in zip(results,results[1:]):
                    self.assertLessEqual(a['areas']['reliable'],b['areas']['reliable'])
                    self.assertLessEqual(a['areas']['failure'],b['areas']['failure'])
    def test_analytic_sphere(self):
        import math
        r=explore('sphere',2,6,4097); exact=math.pi/8
        self.assertLessEqual(r['areas']['reliable']/r['denominator'],exact)
        self.assertGreaterEqual((r['areas']['reliable']+r['areas']['unknown'])/r['denominator'],exact)
        r=explore('sphere',4,6,4097); exact=math.pi**2/32
        self.assertLessEqual(r['areas']['reliable']/r['denominator'],exact)
        self.assertGreaterEqual((r['areas']['reliable']+r['areas']['unknown'])/r['denominator'],exact)
    def test_input_validation(self):
        for args in [('bad',4,5,65),('plane',True,4,65),('plane',9,5,65),('sphere',8,7,65),('sphere',4,5,4098)]:
            with self.assertRaises(ValueError):explore(*args)
    def test_report_replay(self):
        r=run(proposal('highdim-budget'));self.assertTrue(verify(r));r['runs'][0]['denominator']+=1;self.assertFalse(verify(r))
