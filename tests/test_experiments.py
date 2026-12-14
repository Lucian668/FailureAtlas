import json, math, unittest
from failureatlas.experiments import REGISTRY, EXPERIMENTS, run_experiment, phase_map
from failureatlas.cli import build_atlas, canonical

class TestAtlas(unittest.TestCase):
    def test_registry(self):
        self.assertEqual(len(EXPERIMENTS), len(REGISTRY))
        for e in EXPERIMENTS:
            self.assertIn(e.default,e.values)
            self.assertEqual(len(set(e.values)),len(e.values))
            self.assertEqual(tuple(sorted(e.values)),e.values)
    def test_all_outputs(self):
        for e in EXPERIMENTS:
            for v in e.values:
                with self.subTest(id=e.id,value=v):
                    result=run_experiment(e.id,v)
                    self.assertIn(result['status'],['reliable','boundary','failure'])
                    self.assertTrue(math.isfinite(result['metric']))
                    self.assertGreater(len(result['series']),0)
                    for s in result['series']:
                        self.assertEqual(len(s['x']),len(s['y']))
                        self.assertTrue(all(math.isfinite(z) for z in s['x']+s['y']))
    def test_euler(self):
        for h,status in [(.4,'reliable'),(1.,'boundary'),(1.2,'failure')]:
            r=run_experiment('FA-NUM-0001',h);self.assertEqual(r['status'],status)
            for i,y in enumerate(r['series'][0]['y']):self.assertAlmostEqual(y,(1-2*h)**i)
    def test_gradient(self):
        for a,status in [(1.,'reliable'),(2.,'boundary'),(2.1,'failure')]:
            self.assertEqual(run_experiment('FA-OPT-0001',a)['status'],status)
    def test_difference(self):
        e=lambda p:run_experiment('FA-NUM-0002',p)['metric']
        self.assertLess(e(5),e(1));self.assertGreater(e(16),e(5))
    def test_runge(self):
        r=run_experiment('FA-NUM-0003',20);self.assertEqual(r['status'],'failure');self.assertGreater(r['metric'],1)
    def test_jacobi(self):
        for c,status in [(.8,'reliable'),(1.,'boundary'),(1.2,'failure')]:
            r=run_experiment('FA-NUM-0004',c);self.assertEqual(r['status'],status)
            self.assertAlmostEqual(r['series'][0]['y'][3],c**3)
    def test_multiple_tests(self):
        r=run_experiment('FA-STAT-0001',20);self.assertAlmostEqual(r['metric'],1-.95**20);self.assertGreater(r['metric'],.05)
        self.assertLessEqual(r['series'][1]['y'][-1],.05)
        self.assertEqual(run_experiment('FA-STAT-0001',1)['status'],'reliable')
    def test_greedy(self):
        r=run_experiment('FA-OPT-0002',6);self.assertEqual(r['metric'],1);self.assertEqual(r['series'][0]['y'][-1],3);self.assertEqual(r['series'][1]['y'][-1],2)
        # Brute force independent of DP, over all amounts.
        for n in range(1,31):
            opt=min(a+b+(n-4*a-3*b) for a in range(n//4+1) for b in range((n-4*a)//3+1))
            self.assertEqual(run_experiment('FA-OPT-0002',n)['series'][1]['y'][-1],opt)
    def test_simpson(self):
        r=run_experiment('FA-STAT-0002',.2);self.assertLess(r['metric'],0)
        a,b=r['series'];self.assertGreater(a['y'][0],b['y'][0]);self.assertGreater(a['y'][1],b['y'][1]);self.assertLess(a['y'][2],b['y'][2])
    def test_phase(self):
        p=phase_map();self.assertEqual(len(p['cells']),20);self.assertTrue(all(len(r)==20 for r in p['cells']))
        for j,lam in enumerate(p['y']):
            for i,h in enumerate(p['x']):
                v=round(lam*h,10);s='boundary' if v==2 else 'reliable' if v<2 else 'failure';self.assertEqual(p['cells'][j][i],s)
    def test_invalid(self):
        for ident,v in [('unknown',.4),('FA-NUM-0001',float('nan')),('FA-NUM-0001',.1234)]:
            with self.assertRaises(ValueError):run_experiment(ident,v)
    def test_determinism(self):
        self.assertEqual(canonical(build_atlas()),canonical(build_atlas()))
        json.loads(canonical(build_atlas()))

if __name__=='__main__':unittest.main()
