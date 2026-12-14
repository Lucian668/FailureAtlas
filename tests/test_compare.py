import unittest
from fractions import Fraction
from math import exp
from failureatlas.compare import point, compare, METHODS

class CompareTest(unittest.TestCase):
    def test_all_exact_amplifications(self):
        for i in range(1,65):
            for n in range(1,65):
                z=-Fraction(i,2*n)
                q=[1+z,1+z+z*z/2,1+z+z*z/2+z**3/6+z**4/24,1/(1-z)]
                for m,r in point(i,n).items():
                    v=q[METHODS.index(m)]
                    self.assertEqual(r['stable'],abs(v)<1)
                    self.assertEqual(r['q'],float(v))
    def test_endpoint_and_boundary(self):
        p=point(4,1)
        self.assertFalse(p['euler']['stable']);self.assertFalse(p['midpoint']['stable'])
        self.assertTrue(p['rk4']['stable']);self.assertTrue(p['implicit']['stable'])
        self.assertAlmostEqual(p['euler']['error'],1+exp(-2))
    def test_partition_and_reversal(self):
        r=compare();s=compare('rk4','euler')
        self.assertEqual(sum(r['counts'].values()),4096)
        self.assertEqual(r['counts']['onlyA'],s['counts']['onlyB'])
        self.assertEqual(r['counts']['onlyB'],s['counts']['onlyA'])
        self.assertEqual(r['counts']['both']+r['counts']['onlyA'],r['summary']['euler']['reliable'])
    def test_monotone_tolerance_and_cost(self):
        a=compare(tolerance=.001);b=compare(tolerance=.1,solve_cost=8)
        for m in METHODS:self.assertLessEqual(a['summary'][m]['reliable'],b['summary'][m]['reliable'])
        self.assertEqual(b['summary']['implicit']['stable'],4096)
        self.assertEqual(b['summary']['implicit']['cost'],8*64*sum(range(1,65)))
    def test_pareto(self):
        for c in (1,4,16):
            r=compare(solve_cost=c);s=r['summary']
            for m in METHODS:
                dominated=any(s[k]['cost']<=s[m]['cost'] and s[k]['reliable']>=s[m]['reliable'] and (s[k]['cost'],s[k]['reliable'])!=(s[m]['cost'],s[m]['reliable']) for k in METHODS)
                self.assertEqual(m in r['frontier'],not dominated)
    def test_invalid(self):
        for args in [(0,1),(1,65),(True,1)]:
            with self.assertRaises(ValueError):point(*args)
        for kwargs in [dict(a='bad'),dict(b='euler'),dict(tolerance=float('nan')),dict(tolerance=0),dict(solve_cost=0)]:
            with self.assertRaises(ValueError):compare(**kwargs)
