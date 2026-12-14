import unittest, json, subprocess, itertools, copy
from fractions import Fraction
from pathlib import Path
from failureatlas.repair import solve, verify

ROOT=Path(__file__).resolve().parents[1]
def proposal(terms,point=(12,8),weights=(1,2),locked=(False,False),depth=4,budget=4097,margin=0):
    return dict(model=dict(dimension=len(point),depth=depth,budget=budget,terms=terms),point=list(point),weights=list(weights),locked=list(locked),margin=margin)

class RepairTests(unittest.TestCase):
    def test_linear_exact(self):
        p=proposal([[1,0,-1],[1,1,-1],[-1,-1,-1]],point=(12,12))
        r=solve(p); self.assertEqual((r['status'],r['lower'],r['upper']),('optimal',8,8)); self.assertEqual(r['witness'],[4,12])
    def test_lock_and_margin(self):
        p=proposal([[1,0,-1],[-1,-1,-1]],point=(16,8),locked=(True,False),margin=1)
        self.assertEqual(solve(p)['status'],'infeasible')
        p['locked'][0]=False;r=solve(p);self.assertEqual((r['lower'],r['upper']), (1,1));self.assertEqual(r['witness'][0],15)
    def test_already_feasible_and_unresolved(self):
        self.assertEqual(solve(proposal([[-1,-1,-1]]))['upper'],0)
        p=proposal([[4,0,0],[-4,0,-1],[1,-1,-1]],point=(11,8),budget=1,margin=1)
        self.assertEqual(solve(p)['status'],'infeasible')
        p=proposal([[9,0,0],[-6,0,-1],[1,-1,-1]],point=(11,8),budget=65)
        r=solve(p);self.assertEqual(r['status'],'unresolved');self.assertIsNone(r['upper']) # feasible only x=1/3, non-dyadic
    def test_enumerated_grid_and_fraction_witness(self):
        for t in [[[4,0,0],[4,1,1],[-7,0,1],[-1,-1,-1]],[[3,0,1],[-1,-1,-1]],[[4,0,0],[-4,0,-1],[1,-1,-1]]]:
            p=proposal(t,point=(15,13),margin=0);r=solve(p);D=r['grid']
            def g(z):return sum(k*(1 if i<0 else Fraction(z[i],D) if j<0 else Fraction(z[i]*z[j],D*D)) for k,i,j in t)
            vals=[sum(w*abs(a-b) for w,a,b in zip(p['weights'],z,p['point'])) for z in itertools.product(range(D+1),repeat=2) if g(z)<=0]
            if vals:
                self.assertLessEqual(r['lower'],min(vals));self.assertGreaterEqual(r['upper'],min(vals));self.assertLessEqual(g(r['witness']),0)
            if r['upper'] is not None:self.assertLessEqual(r['lower'],r['upper'])
    def test_replay_and_invalid(self):
        p=proposal([[1,0,-1],[-1,-1,-1]]);r=solve(p);self.assertTrue(verify(r));bad=copy.deepcopy(r);bad['upper']=42;self.assertFalse(verify(bad));p['weights'][0]=0
        with self.assertRaises(ValueError):solve(p)
    def test_cross_language(self):
        ps=[proposal([[1,0,-1],[1,1,-1],[-1,-1,-1]],point=(12,12)),proposal([[9,0,0],[-6,0,-1],[1,-1,-1]],budget=65),proposal([[4,0,0],[4,1,1],[-7,0,1],[2,2,-1],[-1,-1,-1]],point=(96,32,96),weights=(1,2,3),locked=(False,False,False),depth=7,margin=2)]
        js="const R=require('./website/studio/repair-model.js');const fs=require('fs');console.log(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(R.solve)))"
        r=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(ps).encode(),cwd=ROOT));self.assertEqual(r,[solve(p) for p in ps])
