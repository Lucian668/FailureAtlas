import json
import shutil
import subprocess
import unittest
from failureatlas.boundary2d import bounds, explore


class BoundaryTests(unittest.TestCase):
    def test_partition(self):
        for model in ('euler','disk'):
            for budget in (1,4,5,66,257,1025):
                r=explore(model,depth=6,budget=budget)
                n=r['n']; covered=set()
                self.assertLessEqual(r['evaluations'],budget)
                self.assertEqual(r['evaluations'],(4*len(r['leaves'])-1)//3)
                for b in r['leaves']:
                    for x in range(b['x'],b['x']+b['w']):
                        for y in range(b['y'],b['y']+b['w']):
                            self.assertNotIn((x,y),covered);covered.add((x,y))
                self.assertEqual(len(covered),n*n)
                self.assertEqual(sum(r['areas'].values()),n*n)
    def test_exact_bounds(self):
        for model in ('euler','disk'):
            r=explore(model,depth=6,budget=1025);n=r['n']
            for b in r['leaves']:
                values=[]
                for x in range(b['x'],b['x']+b['w']+1):
                    for y in range(b['y'],b['y']+b['w']+1):
                        score=(n+8*x)*(n+8*y)-16*n*n if model=='euler' else 4*((2*x-n)**2+(2*y-n)**2)-n*n
                        values.append(score)
                self.assertEqual((min(values),max(values)),(b['lo'],b['hi']))
                if b['state']=='reliable':self.assertLess(max(values),0)
                if b['state']=='failure':self.assertGreater(min(values),0)
    def test_area_brackets(self):
        from math import pi, log
        # Euler: v < (16/(1+8u)-1)/8, clipped to [0,1].
        a=7/72;b=1 # threshold v=1 at u=7/72; v=0 beyond domain
        exact_euler=a+((16/8)*log((1+8*b)/(1+8*a))-(b-a))/8
        for model,exact in [('disk',pi/16),('euler',exact_euler)]:
            r=explore(model,depth=9,budget=16385);a=r['areas'];n=r['n']**2
            self.assertLessEqual(a['reliable']/n,exact)
            self.assertGreaterEqual((a['reliable']+a['unknown'])/n,exact)
    def test_budget_monotonic(self):
        for model in ('euler','disk'):
            unknown=[explore(model,depth=8,budget=b)['areas']['unknown'] for b in (1,5,65,257,1025,4097,16385)]
            self.assertEqual(unknown,sorted(unknown,reverse=True));self.assertLess(unknown[-1],unknown[0])
    def test_critical_and_invalid(self):
        self.assertEqual(explore('disk',depth=0,budget=1)['leaves'][0]['reason'],'depth')
        self.assertEqual(bounds('disk',4,3,2,0),(0,0))
        self.assertEqual(explore('euler',depth=8,budget=4)['leaves'][0]['reason'],'budget')
        for args in [dict(depth=11),dict(depth=True),dict(budget=0),dict(model='bad')]:
            with self.assertRaises(ValueError):explore(**args)
    @unittest.skipUnless(shutil.which('node'),'Node required for cross-language parity')
    def test_javascript_parity(self):
        cases=[(m,d,b) for m in ('euler','disk') for d,b in [(0,1),(4,66),(8,1025),(10,4097)]]
        js="const M=require('./website/boundaries/model.js'); console.log(JSON.stringify("+json.dumps(cases)+".map(c=>M.explore(...c))))"
        actual=json.loads(subprocess.check_output(['node','-e',js],text=True))
        self.assertEqual(actual,[explore(m,depth=d,budget=b) for m,d,b in cases])
