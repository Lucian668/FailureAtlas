"""A fixed-horizon, sampled reliability benchmark with exact stability signs."""
import argparse
import json
from math import exp, isfinite

METHODS = ('euler', 'midpoint', 'rk4', 'implicit')
GRID = 64


def point(i, n):
    """lambda=i/8, T=4, h=4/n; amplification is an exact rational."""
    if type(i) is not int or type(n) is not int or not 1 <= i <= GRID or not 1 <= n <= GRID:
        raise ValueError('i and n must be integers in [1,64]')
    d = 2*n
    ratios = ((d-i,d), (2*d*d-2*i*d+i*i,2*d*d),
              (24*d**4-24*i*d**3+12*i*i*d*d-4*i**3*d+i**4,24*d**4),
              (d,d+i))
    truth = exp(-i/2)
    return {m: {'stable': abs(a)<b, 'error': abs((a/b)**n-truth),
                'q':a/b, 'value':(a/b)**n, 'rhs': n*s, 'solves': n if m=='implicit' else 0}
            for m,(a,b),s in zip(METHODS,ratios,(1,2,4,0))}


def compare(a='euler', b='rk4', tolerance=.01, solve_cost=4):
    """Uniform 64x64 discrete grid; no continuous-area or timing claim."""
    if a not in METHODS or b not in METHODS or a==b:
        raise ValueError('Choose two distinct methods')
    if isinstance(tolerance,bool) or not isfinite(tolerance) or not 0<tolerance<=1:
        raise ValueError('Tolerance must be in (0,1]')
    if type(solve_cost) is not int or not 1<=solve_cost<=16:
        raise ValueError('Solve cost must be an integer in [1,16]')
    counts = dict(both=0, onlyA=0, onlyB=0, neither=0)
    summary = {m:dict(stable=0, reliable=0, cost=0) for m in METHODS}
    cells=[]
    for i in range(1,GRID+1):
        for n in range(1,GRID+1):
            p=point(i,n)
            good={m:r['stable'] and r['error']<=tolerance for m,r in p.items()}
            key='both' if good[a] and good[b] else 'onlyA' if good[a] else 'onlyB' if good[b] else 'neither'
            counts[key]+=1; cells.append(key)
            for m,r in p.items():
                s=summary[m]; s['stable']+=int(r['stable']); s['reliable']+=int(good[m]); s['cost']+=r['rhs']+solve_cost*r['solves']
    frontier=[m for m in METHODS if not any(summary[k]['reliable']>=summary[m]['reliable'] and summary[k]['cost']<=summary[m]['cost'] and (summary[k]['reliable']>summary[m]['reliable'] or summary[k]['cost']<summary[m]['cost']) for k in METHODS)]
    return dict(schema='fa-compare-1', a=a,b=b,tolerance=tolerance,solveCost=solve_cost,grid=GRID,counts=counts,summary=summary,cells=cells,frontier=frontier)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--a',choices=METHODS,default='euler');p.add_argument('--b',choices=METHODS,default='rk4')
    p.add_argument('--tolerance',type=float,default=.01);p.add_argument('--solve-cost',type=int,default=4)
    args=p.parse_args(); print(json.dumps(compare(args.a,args.b,args.tolerance,args.solve_cost),allow_nan=False))

if __name__=='__main__': main()
