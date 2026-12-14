"""Exact dyadic certificates for custom sparse quadratic margins. No eval or external code."""
import argparse
import heapq
import json

STRATEGIES = ('natural', 'centered', 'adaptive')

def validate(p):
    if not isinstance(p, dict) or set(p) != {'dimension','depth','budget','terms'}:
        raise ValueError('Invalid proposal fields')
    d, depth, budget, terms = (p[k] for k in ('dimension','depth','budget','terms'))
    if any(type(v) is not int for v in (d,depth,budget)) or not (2<=d<=6 and 1<=depth<=8 and 1<=budget<=16001) or not isinstance(terms,list) or not 1<=len(terms)<=28:
        raise ValueError('Invalid study bounds')
    seen=set()
    for t in terms:
        if not isinstance(t,list) or len(t)!=3 or any(type(v) is not int for v in t): raise ValueError('Invalid term')
        k,i,j=t
        if abs(k)>100 or not -1<=i<d or not -1<=j<d or (i==-1 and j!=-1) or (j!=-1 and i>j) or (i,j) in seen: raise ValueError('Invalid or duplicate term')
        seen.add((i,j))
    return p

def bounds(terms,l,u,D,centered=True):
    d=len(l); m=[x+y for x,y in zip(l,u)]; r=[y-x for x,y in zip(l,u)]
    grad=[0]*d; gl=[0]*d; gu=[0]*d; a=b=c=rl=ru=0
    def add(i,k,x,y):
        gl[i]+=min(k*x,k*y); gu[i]+=max(k*x,k*y)
    for k,i,j in terms:
        if i<0: x=y=4*D*D; c+=k*x
        elif j<0:
            x=4*D*l[i]; y=4*D*u[i]; c+=k*2*D*m[i]; grad[i]+=k*2*D; add(i,k,2*D,2*D)
        else:
            x=4*l[i]*l[j]; y=4*u[i]*u[j]; c+=k*m[i]*m[j]; grad[i]+=k*m[j]; grad[j]+=k*m[i]
            add(i,k,2*l[j],2*u[j]); add(j,k,2*l[i],2*u[i]); v=k*r[i]*r[j]
            rl+=min(0,v) if i==j else -abs(v); ru+=max(0,v) if i==j else abs(v)
        a+=min(k*x,k*y); b+=max(k*x,k*y)
    radius=sum(abs(v)*w for v,w in zip(grad,r))
    if centered: a=max(a,c-radius+rl); b=min(b,c+radius+ru)
    return a,b,[max(abs(x),abs(y))*w for x,y,w in zip(gl,gu,r)]

def run(p,strategy='adaptive'):
    validate(p)
    if strategy not in STRATEGIES: raise ValueError('Unknown strategy')
    from math import prod
    D=2**p['depth']; d=p['dimension']; total=D**d; heap=[]; leaves={}; history=[]; serial=evaluations=R=F=U=0
    def classify(l,u):
        nonlocal serial,evaluations,R,F,U
        lo,hi,weights=bounds(p['terms'],l,u,D,strategy!='natural'); widths=[y-x for x,y in zip(l,u)]; volume=prod(widths)
        status='safe' if hi<0 else 'fail' if lo>0 else 'unknown'; ident=serial; serial+=1; evaluations+=1
        q=dict(id=ident,l=l,u=u,lo=lo,hi=hi,volume=volume,status=status); leaves[ident]=q
        if status=='safe': R+=volume
        elif status=='fail': F+=volume
        else:
            U+=volume; axes=[i for i in range(d) if widths[i]>1]
            if axes:
                axis=max(axes,key=lambda i:((weights[i] if strategy=='adaptive' else widths[i]),widths[i],-i))
                heapq.heappush(heap,(-volume,ident,axis))
    def record(): history.append([evaluations,R,F,U])
    classify([0]*d,[D]*d); record()
    while heap and evaluations+2<=p['budget']:
        _,ident,i=heapq.heappop(heap); q=leaves.pop(ident); U-=q['volume']; m=(q['l'][i]+q['u'][i])//2
        a=q['u'].copy(); b=q['l'].copy(); a[i]=b[i]=m; classify(q['l'],a); classify(b,q['u'])
        if (evaluations+1)%128==0: record()
    if history[-1][0]!=evaluations: record()
    assert R+F+U==total
    return dict(strategy=strategy,scale=4*D*D,grid=D,total=total,evaluations=evaluations,safe=R,fail=F,unknown=U,reason='budget' if heap else 'resolution-or-certified',history=history,cells=list(leaves.values()))

def radius(run, point):
    """L-infinity lower bound to nonnegative margin and upper bound via positive witness."""
    if len(point)!=len(run['cells'][0]['l']) or any(type(x) is not int or not 0<=x<=run['grid'] for x in point): raise ValueError('Invalid point')
    lower=upper=float('inf'); witness=None
    for q in run['cells']:
        if q['status']=='safe': continue
        lower=min(lower,max(max(a-x,x-b,0) for x,a,b in zip(point,q['l'],q['u'])))
        if q['status']=='fail':
            mid=[(a+b)/2 for a,b in zip(q['l'],q['u'])]; v=max(abs(x-y) for x,y in zip(point,mid))
            if v<upper: upper=v; witness=mid
    D=run['grid']
    return dict(lower=lower/D if lower!=float('inf') else None,upper=upper/D if upper!=float('inf') else None,witness=[x/D for x in witness] if witness else None)

def study(p): return dict(schema='fa-quadratic-certificate-1',proposal=p,runs=[run(p,s) for s in STRATEGIES])

def verify(report):
    try:
        expected=study(report['proposal'])
        if 'inspection' in report:
            i=report['inspection']; r=next(r for r in expected['runs'] if r['strategy']==i['strategy']); expected['inspection']=dict(strategy=i['strategy'],point=i['point'],**radius(r,i['point']))
        return expected==report and json.dumps(report,allow_nan=False) is not None
    except (ValueError,TypeError,KeyError,OverflowError,StopIteration): return False

def main():
    ap=argparse.ArgumentParser(description=__doc__); group=ap.add_mutually_exclusive_group(required=True); group.add_argument('--proposal'); group.add_argument('--verify'); a=ap.parse_args()
    with open(a.proposal or a.verify,encoding='utf-8') as f: data=json.load(f)
    if a.verify:
        ok=verify(data); print(json.dumps({'verified':ok})); return 0 if ok else 1
    print(json.dumps(study(data),separators=(',',':'))); return 0
if __name__=='__main__': raise SystemExit(main())
