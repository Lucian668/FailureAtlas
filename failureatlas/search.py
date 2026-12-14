"""Budgeted numerical boundary searches and finite exact counterexample searches."""
from math import isfinite
from typing import Callable


def search_boundary(score: Callable[[float], float], lo: float, hi: float, *,
                    tolerance: float=1e-6, grid: int=16, budget: int=256) -> dict:
    """Scan uniformly then refine observed sign changes; positive score means failure.

    No continuity check is possible from samples alone. Under continuity each
    opposite-sign bracket contains a zero. Same-sign gaps remain unverified.
    """
    if not all(map(isfinite,(lo,hi,tolerance))) or lo>=hi or tolerance<=0:
        raise ValueError('Require finite lo < hi and positive tolerance')
    if not isinstance(grid,int) or not isinstance(budget,int) or grid<1 or budget<grid+1:
        raise ValueError('Budget must cover initial grid')
    values={}
    def evaluate(x):
        if x not in values:
            y=float(score(x))
            if not isfinite(y):raise ValueError('Nonfinite score')
            values[x]=y
        return values[x]
    xs=[lo+(hi-lo)*i/grid for i in range(grid)]+[hi]
    if len(set(xs))!=len(xs):raise ValueError('Grid below floating-point resolution')
    for x in xs:evaluate(x)
    # Refine widest unresolved bracket first, so budget is shared fairly.
    brackets=[(a,b) for a,b in zip(xs,xs[1:]) if (values[a]<0<values[b] or values[b]<0<values[a])]
    while len(values)<budget:
        candidates=[(b-a,i,a,b) for i,(a,b) in enumerate(brackets) if b-a>tolerance and a+(b-a)/2 not in (a,b)]
        if not candidates:break
        _,i,a,b=max(candidates);m=a+(b-a)/2;y=evaluate(m)
        if y==0:brackets.pop(i)
        elif (values[a]<0<y or y<0<values[a]):brackets[i]=(a,m)
        else:brackets[i]=(m,b)
    return {'evaluations':len(values),'budget':budget,'tolerance':tolerance,
            'sampled_zeros':sorted(x for x,y in values.items() if y==0),
            'brackets':[{'lo':a,'hi':b,'score_lo':values[a],'score_hi':values[b],
                         'resolved':b-a<=tolerance} for a,b in sorted(brackets)],
            'samples':[{'x':x,'score':values[x]} for x in sorted(values)],
            'scope':'Sampled sign changes only; zero existence in brackets assumes continuity. Other roots or tangencies may be missed.'}


def minimum_coin_counterexample(coins, max_amount: int=1000) -> dict:
    """Exhaustive ordered search over amounts 1..max_amount; requires coin 1."""
    coins=tuple(coins)
    if not coins or any(type(c) is not int or c<=0 for c in coins) or 1 not in coins:
        raise ValueError('Use positive integer denominations including 1')
    if type(max_amount) is not int or max_amount<1:raise ValueError('Positive integer bound required')
    coins=sorted(set(coins),reverse=True);dp=[0];prev=[0]
    for n in range(1,max_amount+1):
        c=min((c for c in coins if c<=n),key=lambda c:dp[n-c]);dp.append(dp[n-c]+1);prev.append(c)
        remainder=n;counts=[]
        for c in coins:
            q,remainder=divmod(remainder,c);counts.append(q)
        if sum(counts)>dp[n]:
            greedy=[c for c,q in zip(coins,counts) for _ in range(q)]
            optimum=[];r=n
            while r:optimum.append(prev[r]);r-=prev[r]
            return {'coins':coins,'amount':n,'greedy':greedy,'optimal':optimum,
                    'checked_through':n,'minimal':True,'scope':'Exact minimum positive integer amount for these denominations'}
    return {'coins':coins,'amount':None,'checked_through':max_amount,'minimal':False,
            'scope':'No counterexample within tested bound; not a proof of global optimality'}


def euler_boundary(lam=2.,**kwargs):
    if not isfinite(lam) or lam<=0:raise ValueError('Positive decay rate required')
    return search_boundary(lambda h:abs(1-lam*h)-1,**kwargs)
