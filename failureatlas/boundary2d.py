"""Budgeted quadtree using exact integer bounds on a dyadic lattice.

Only the registered analytic models are certified. Unknown is not failure.
"""
import argparse
import json
from collections import deque

MODELS = ('euler', 'disk')


def bounds(model, n, x, y, w):
    """Exact range of an integer-scaled continuous score on a closed box."""
    if model == 'euler':
        # h=1/4+2u, lambda=1/2+4v; positive h, lambda.
        return ((n+8*x)*(n+8*y)-16*n*n,
                (n+8*(x+w))*(n+8*(y+w))-16*n*n)
    if model == 'disk':
        # g=16[(u-1/2)^2+(v-1/2)^2]-1.
        def square(a, b):
            return (0 if a <= 0 <= b else min(a*a,b*b), max(a*a,b*b))
        a,b=square(2*x-n,2*(x+w)-n)
        c,d=square(2*y-n,2*(y+w)-n)
        return 4*(a+c)-n*n, 4*(b+d)-n*n
    raise ValueError('Unknown model')


def explore(model='euler', *, depth=8, budget=1025):
    """Return a partition; counts include parent boxes, budget never exceeded.

    Scores <0 are reliable, >0 failed, and =0 critical. Both bounds
    must be strict to certify a region. Mixed boxes are refined breadth-first.
    Depth <=10 keeps all arithmetic exact in the Python and JS implementations.
    """
    if model not in MODELS or type(depth) is not int or not 0 <= depth <= 10 or type(budget) is not int or not 1 <= budget <= 200001:
        raise ValueError('Use a known model, depth 0..10, budget 1..200001')
    n=2**depth
    queue=deque([(0,0,n,0)])
    leaves=[]; evaluated=1
    areas={s:0 for s in ('reliable','failure','unknown')}
    while queue:
        x,y,w,d=queue.popleft()
        lo,hi=bounds(model,n,x,y,w)
        state='reliable' if hi<0 else 'failure' if lo>0 else 'unknown'
        if state=='unknown' and d<depth and evaluated+4<=budget:
            h=w//2
            queue.extend((x+dx,y+dy,h,d+1) for dy in (0,h) for dx in (0,h))
            evaluated+=4
            continue
        reason=('depth' if d==depth else 'budget') if state=='unknown' else 'certified'
        leaves.append(dict(x=x,y=y,w=w,depth=d,lo=lo,hi=hi,state=state,reason=reason))
        areas[state]+=w*w
    return dict(model=model,depth=depth,budget=budget,n=n,evaluations=evaluated,areas=areas,leaves=leaves)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model',choices=MODELS,default='euler')
    p.add_argument('--depth',type=int,default=8)
    p.add_argument('--budget',type=int,default=1025)
    a=p.parse_args()
    try: print(json.dumps(explore(a.model,depth=a.depth,budget=a.budget),separators=(',',':')))
    except ValueError as e: p.error(str(e))


if __name__=='__main__':main()
