import math, unittest
from failureatlas.search import search_boundary, euler_boundary, minimum_coin_counterexample

class SearchTests(unittest.TestCase):
    def test_analytic_euler(self):
        for lam in (.7,2.,3.1):
            root=2/lam
            r=euler_boundary(lam,lo=.13,hi=4.,grid=13,budget=100,tolerance=1e-7)
            self.assertEqual(len(r['brackets']),1)
            b=r['brackets'][0];self.assertLessEqual(b['lo'],root);self.assertGreaterEqual(b['hi'],root);self.assertTrue(b['resolved'])
    def test_two_crossings(self):
        r=search_boundary(lambda x:(x-.23)*(x-.72),0,1,grid=10)
        self.assertEqual(len(r['brackets']),2)
        for b,x in zip(r['brackets'],(.23,.72)):self.assertLessEqual(b['lo'],x);self.assertGreaterEqual(b['hi'],x)
    def test_budget(self):
        r=search_boundary(lambda x:x-.73,0,1,grid=4,budget=5)
        self.assertEqual(r['evaluations'],5);self.assertFalse(r['brackets'][0]['resolved'])
    def test_zero_and_missed_tangent(self):
        self.assertEqual(search_boundary(lambda x:x-.5,0,1,grid=4)['sampled_zeros'],[.5])
        self.assertEqual(search_boundary(lambda x:(x-.47)**2,0,1,grid=4)['brackets'],[])
    def test_invalid(self):
        for f,kwargs in [(lambda x:x,{'grid':5,'budget':4}),(lambda x:math.nan,{}),(lambda x:x,{'tolerance':0})]:
            with self.assertRaises(ValueError):search_boundary(f,0,1,**kwargs)
        with self.assertRaises(ValueError):minimum_coin_counterexample([2,3])
    def test_coins_exact(self):
        r=minimum_coin_counterexample([1,3,4]);self.assertEqual(r['amount'],6);self.assertEqual(r['greedy'],[4,1,1]);self.assertEqual(r['optimal'],[3,3]);self.assertTrue(r['minimal'])
        # Independent exhaustive enumeration for all earlier amounts.
        for n in range(1,6):
            optimum=min(a+b+n-4*a-3*b for a in range(n//4+1) for b in range((n-4*a)//3+1))
            q,rem=divmod(n,4);p,rem=divmod(rem,3);self.assertEqual(q+p+rem,optimum)
    def test_coins_no_witness(self):
        r=minimum_coin_counterexample([1,5,10,25],100);self.assertIsNone(r['amount']);self.assertFalse(r['minimal']);self.assertEqual(r['checked_through'],100)
