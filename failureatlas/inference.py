"""Independent replay of fixed-plan paired or whole-group percentile bootstrap."""
import argparse
import csv
import io
import json
from pathlib import Path
from .correction import replay, same

KEYS = ('overall', 'subgroup', 'complement', 'versusGlobal')

def analyze(source, c):
    replay(source)
    if (set(c) != {'unit','confidence','replicates','seed','adjust'} or c['unit'] not in ('row','group')
            or type(c['confidence']) is not int or c['confidence'] not in (90,95,99)
            or type(c['replicates']) is not int or c['replicates'] not in (1000,2000,5000)
            or type(c['seed']) is not int or not 0 <= c['seed'] <= 4294967295 or type(c['adjust']) is not bool):
        raise ValueError('Invalid bootstrap settings')
    from .data_audit import SPACE
    records = [r for r in csv.reader(io.StringIO(source['text'].removeprefix('\ufeff'), newline=''), delimiter=source['delimiter'], strict=True) if any(v != '' for v in r)]
    records[0] = [v.strip(SPACE) for v in records[0]]
    group = source['plan']['config']['group']
    if c['unit']=='group' and group is None:
        raise ValueError('Group bootstrap requires a frozen group column')
    gi = records[0].index(group) if group else None
    units = {}
    for row in source['result']['rows']:
        key = records[row['id']][gi].strip(SPACE) if c['unit']=='group' else row['id']
        n,s = units.setdefault(key, ([0]*4,[0.0]*4))
        gain = row['before']-row['after']
        for i,v in ((0,gain),(1 if row['member'] else 2,gain),(3,row['globalLoss']-row['after'])):
            n[i]+=1; s[i]+=v
    a=list(units.values())
    if len(a)*c['replicates']>10_000_000: raise ValueError('Bootstrap budget exceeds 10 million unit draws')
    n=[sum(u[0][i] for u in a) for i in range(4)]
    s=[sum(u[1][i] for u in a) for i in range(4)]
    support=[sum(u[0][i]>0 for u in a) for i in range(4)]
    seed=c['seed']; k=len(a); maximum=2**32-2**32%k
    draws=[[] for _ in KEYS]; missing=[0]*4
    for _ in range(c['replicates']):
        nn=[0]*4; ss=[0.0]*4
        for _ in range(k):
            while True:
                seed=(seed+0x6D2B79F5)&0xffffffff
                t=((seed^(seed>>15))*(seed|1))&0xffffffff
                t=(t^((t+((t^(t>>7))*(t|61)))&0xffffffff))&0xffffffff
                v=(t^(t>>14))&0xffffffff
                if v<maximum: break
            un,us=a[v%k]
            for i in range(4): nn[i]+=un[i]; ss[i]+=us[i]
        for i in range(4):
            if nn[i]: draws[i].append(ss[i]/nn[i])
            else: missing[i]+=1
    tail=(100-c['confidence'])/100/(2*(4 if c['adjust'] else 1))
    def q(d,p):
        pos=(len(d)-1)*p; l=int(pos)
        return d[l]+(d[min(l+1,len(d)-1)]-d[l])*(pos-l)
    effects=[]
    for i,key in enumerate(KEYS):
        d=draws[i]; d.sort(); eligible=support[i]>=10 and not missing[i]
        status='empty' if not n[i] else 'low-support' if support[i]<10 else 'empty-resamples' if missing[i] else 'constant' if d[0]==d[-1] else 'estimated'
        effects.append(dict(key=key,n=n[i],units=support[i],point=s[i]/n[i] if n[i] else None,lo=q(d,tail) if eligible else None,hi=q(d,1-tail) if eligible else None,missing=missing[i],status=status))
    return dict(schema='fa-bootstrap-result-1',config=c,totalUnits=k,tail=tail,effects=effects,draws=draws)

def verify(r):
    if r.get('schema')!='fa-bootstrap-report-1': raise ValueError('Invalid bootstrap report')
    result=analyze(r['source'],r['result']['config'])
    if not same(result,r['result']): raise ValueError('Bootstrap report mismatch')
    return {'verified':True,'effects':result['effects'],'totalUnits':result['totalUnits']}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--verify',required=True,type=Path); a=p.parse_args()
    try:
        if a.verify.stat().st_size>8_000_000: raise ValueError('Report too large')
        print(json.dumps(verify(json.loads(a.verify.read_text(encoding='utf-8')))));return 0
    except (ValueError,KeyError,TypeError,AttributeError,OSError,OverflowError,csv.Error) as e:
        print(json.dumps({'verified':False,'error':str(e)}));return 1

if __name__=='__main__':raise SystemExit(main())
