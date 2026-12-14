"""Certified weighted-L1 repair of bounded quadratic margins on [0,1]^d."""
import argparse
import heapq
import json
from .certify import validate as validate_model, bounds


def validate(p):
    if not isinstance(p, dict) or set(p) != {'model', 'point', 'weights', 'locked', 'margin'}:
        raise ValueError('Invalid repair proposal')
    m = validate_model(p['model']); d = m['dimension']; D = 2**m['depth']
    for key, lo, hi in [('point',0,D),('weights',1,100)]:
        v=p[key]
        if not isinstance(v,list) or len(v)!=d or any(type(x) is not int or not lo<=x<=hi for x in v):
            raise ValueError('Invalid '+key)
    if not isinstance(p['locked'],list) or len(p['locked'])!=d or any(type(x) is not bool for x in p['locked']):
        raise ValueError('Invalid locks')
    if type(p['margin']) is not int or not 0<=p['margin']<=160:
        raise ValueError('Margin must be an integer in [0,160] (sixteenths)')
    return p


def solve(p):
    validate(p); m=p['model']; D=2**m['depth']; scale=4*D*D; d=m['dimension']; x=p['point']; w=p['weights']; terms=m['terms']
    threshold=-p['margin']*scale//16
    # At depth=1 scale=16; threshold is exact for all permitted depths.
    heap=[]; serial=boxes=probes=pruned=0; best=None; witness=None; witness_value=None; terminal=None; history=[]
    def value(z):
        return sum(k*(scale if i<0 else 4*D*z[i] if j<0 else 4*z[i]*z[j]) for k,i,j in terms)
    def cost(z): return sum(a*abs(b-c) for a,b,c in zip(w,z,x))
    def probe(z):
        nonlocal probes,best,witness,witness_value
        probes+=1; v=value(z); c=cost(z)
        if v<=threshold and (best is None or c<best): best,witness,witness_value=c,z[:],v
        return v<=threshold
    def add(l,u):
        nonlocal boxes,serial,pruned,terminal
        boxes+=1; serial+=1
        near=[max(a,min(b,c)) for a,b,c in zip(l,u,x)]; lb=cost(near)
        if best is not None and lb>=best: pruned+=1; return
        lo,hi,scores=bounds(terms,l,u,D,True)
        if lo>threshold: pruned+=1; return
        if probe(near): pruned+=1; return  # nearest point attains the box lower bound
        # Bound the greatest possible decrease per weighted grid-coordinate unit.
        # The projection identity cost(z)=lb+cost_from_near(z) holds within Q.
        gl=[0]*d; gu=[0]*d
        def grad(i,k,a,b):
            gl[i]+=min(k*a,k*b); gu[i]+=max(k*a,k*b)
        for k,i,j in terms:
            if i<0: continue
            if j<0: grad(i,k,4*D,4*D)
            else:
                grad(i,k,4*l[j],4*u[j]); grad(j,k,4*l[i],4*u[i])
        M=0; W=1
        for i in range(d):
            a=max(abs(gl[i]),abs(gu[i])) if u[i]>l[i] else 0
            if a*W>M*w[i]: M,W=a,w[i]
        if M==0: pruned+=1; return
        lb+=(value(near)-threshold)*W//M
        if best is not None and lb>=best: pruned+=1; return
        mid=[(a+b)//2 for a,b in zip(l,u)]
        far=[b if c-a<=b-c else a for a,b,c in zip(l,u,near)]
        if mid!=near: probe(mid)
        if far!=near and far!=mid: probe(far)
        if best is not None and lb>=best: pruned+=1; return
        axes=[i for i in range(d) if u[i]-l[i]>1]
        if not axes:
            terminal=lb if terminal is None else min(terminal,lb); return
        axis=max(axes,key=lambda i:(scores[i],u[i]-l[i],-i))
        heapq.heappush(heap,(lb,serial,l,u,axis))
    def lower():
        v=[a for a in (best,terminal,heap[0][0] if heap else None) if a is not None]
        return min(v) if v else None
    def record(): history.append([boxes,lower(),best])
    add([x[i] if p['locked'][i] else 0 for i in range(d)], [x[i] if p['locked'][i] else D for i in range(d)])
    record()
    while heap and boxes+2<=m['budget'] and (best is None or heap[0][0]<best):
        _,_,l,u,i=heapq.heappop(heap); mid=(l[i]+u[i])//2; a=u[:]; b=l[:]; a[i]=b[i]=mid
        add(l,a); add(b,u)
        if (boxes+1)%128==0: record()
    if history[-1][0]!=boxes: record()
    lb=lower()
    status='optimal' if best is not None and lb==best else 'infeasible' if lb is None else 'bounded' if best is not None else 'unresolved'
    return dict(schema='fa-repair-1',proposal=p,grid=D,scale=scale,threshold=threshold,initial=value(x),lower=lb,upper=best,witness=witness,witnessValue=witness_value,boxes=boxes,probes=probes,pruned=pruned,status=status,history=history)


def verify(r):
    try: return solve(r['proposal'])==r
    except (KeyError,TypeError,ValueError,OverflowError): return False

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--proposal');g.add_argument('--verify');a=ap.parse_args()
    with open(a.proposal or a.verify,encoding='utf-8') as f: data=json.load(f)
    if a.verify:
        ok=verify(data);print(json.dumps({'verified':ok}));raise SystemExit(0 if ok else 1)
    print(json.dumps(solve(data),separators=(',',':')))
