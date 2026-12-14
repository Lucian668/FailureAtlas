import json
import random
import subprocess
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path
from failureatlas.certify import bounds, run, study, verify, radius, validate

P=dict(dimension=3,depth=5,budget=513,terms=[[-1,-1,-1],[4,0,0],[4,1,1],[-7,0,1],[2,2,-1]])

def value(terms,x):
    return sum(k*(1 if i<0 else x[i])*(1 if j<0 else x[j]) for k,i,j in terms)

class CertificateTests(unittest.TestCase):
    def test_bounds_fraction_reference(self):
        rng=random.Random(20261214);D=16
        for _ in range(80):
            d=3;l=[rng.randrange(D) for _ in range(d)];u=[rng.randrange(a+1,D+1) for a in l]
            t=[[rng.randrange(-10,11),i,j] for i,j in [(-1,-1),(0,-1),(1,-1),(2,-1),(0,0),(0,1),(0,2),(1,1),(1,2),(2,2)]]
            a,b,_=bounds(t,l,u,D,False);c,e,_=bounds(t,l,u,D,True);self.assertTrue(a<=c<=e<=b)
            for pt in product(*[(Fraction(aa,D),Fraction(aa+bb,2*D),Fraction(bb,D)) for aa,bb in zip(l,u)]):
                self.assertLessEqual(c,value(t,pt)*4*D*D);self.assertLessEqual(value(t,pt)*4*D*D,e)
    def test_partition_and_budget(self):
        p=dict(P,dimension=3,depth=3,budget=200)
        for r in study(p)['runs']:
            D=r['grid'];covered=set()
            for q in r['cells']:
                self.assertEqual(q['status'],'safe' if q['hi']<0 else 'fail' if q['lo']>0 else 'unknown')
                points=set(product(*(range(a,b) for a,b in zip(q['l'],q['u']))));self.assertFalse(covered&points);covered|=points
            self.assertEqual(len(covered),D**3);self.assertEqual(r['safe']+r['fail']+r['unknown'],r['total']);self.assertLessEqual(r['evaluations'],p['budget'])
            self.assertTrue(all(a[3]>=b[3] for a,b in zip(r['history'],r['history'][1:])))
    def test_radius_plane(self):
        p=dict(dimension=2,depth=6,budget=4097,terms=[[-1,-1,-1],[2,0,-1]])
        for r in study(p)['runs']:
            result=radius(r,[16,32]);self.assertLessEqual(result['lower'],.25);self.assertGreaterEqual(result['upper'],.25)
            self.assertGreater(value(p['terms'],result['witness']),0)
    def test_verify_tamper(self):
        s=study(P);s['inspection']=dict(strategy='adaptive',point=[8,8,8],**radius(s['runs'][2],[8,8,8]));self.assertTrue(verify(s));s['inspection']['lower']=2;self.assertFalse(verify(s));s=study(P);s['runs'][0]['cells'][0]['hi']+=1;self.assertFalse(verify(s))
    def test_validation(self):
        for p in [dict(P,budget=True),dict(P,dimension=7),dict(P,terms=[[101,0,-1]]),dict(P,terms=[[1,1,0]]),dict(P,terms=[[1,0,-1],[2,0,-1]]),dict(P,code='bad')]:
            with self.assertRaises(ValueError):validate(p)
    def test_constants_and_touch(self):
        for k,status in [(-1,'safe'),(1,'fail'),(0,'unknown')]:
            r=run(dict(dimension=2,depth=2,budget=1,terms=[[k,-1,-1]]));self.assertEqual(r['cells'][0]['status'],status)
        p=dict(dimension=2,depth=5,budget=2049,terms=[[1,-1,-1],[-4,0,-1],[4,0,0],[1,1,1]])
        r=run(p);self.assertEqual(r['safe'],0);self.assertGreater(r['unknown'],0)
    def test_cross_language(self):
        cases=[P,dict(P,depth=4,budget=128),dict(dimension=6,depth=4,budget=257,terms=[[-1,-1,-1],[2,0,0],[-2,3,5],[3,4,-1]])]
        script="const M=require('./website/labs/certify/model.js');let p=JSON.parse(process.argv[1]);console.log(JSON.stringify(p.map(x=>{const s=M.study(x);return [s,M.radius(s.runs[2],Array(x.dimension).fill(s.runs[2].grid/2))]})))"
        actual=json.loads(subprocess.check_output(['node','-e',script,json.dumps(cases)],cwd=Path(__file__).resolve().parents[1]))
        for p,(report,r) in zip(cases,actual):self.assertEqual(report,study(p));self.assertEqual(r,radius(report['runs'][2],[report['runs'][2]['grid']//2]*p['dimension']))
