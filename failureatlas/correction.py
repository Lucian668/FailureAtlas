"""Independently replay a frozen subgroup correction and its final-test evidence.

Validates the chosen rule, fit and held-out statistics, not candidate-search
completeness or provenance/independence of uploaded data.
"""
import argparse
import csv
import io
import json
import math
import statistics
from pathlib import Path
from .data_audit import numeric, SPACE


def same(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same(v, b[k]) for k, v in a.items())
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if type(a) in (int, float):
        return type(b) in (int, float) and math.isfinite(b) and math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-8)
    return type(a) is type(b) and a == b


def replay(r):
    if r['schema'] != 'fa-correction-report-1' or r['plan']['schema'] != 'fa-correction-plan-1':
        raise ValueError('invalid schema')
    plan = r['plan']; c = plan['config']; text = r['text']; delimiter = r['delimiter']
    if not isinstance(text, str) or len(text.encode('utf-16-le')) // 2 > 1_000_000 or delimiter not in (',', '\t'):
        raise ValueError('invalid dataset')
    records = [x for x in csv.reader(io.StringIO(text.removeprefix('\ufeff'), newline=''), delimiter=delimiter, strict=True) if any(v != '' for v in x)]
    if not 2 <= len(records) <= 10001: raise ValueError('row limit')
    h = [x.strip(SPACE) for x in records[0]]
    if not 2 <= len(h) <= 32 or len(set(h)) != len(h) or any(not x or len(x)>100 for x in h) or any(len(x)!=len(h) for x in records[1:]): raise ValueError('invalid headers')
    if set(c) != {'truth','prediction','split','group','features','minSupport','penalty','depth','cap'}: raise ValueError('invalid config keys')
    fixed=[c[k] for k in ('truth','prediction','split')]; group=c['group']; features=c['features']; support=c['minSupport']; cap=c['cap']; penalty=c['penalty']; depth=c['depth']
    if len(set(fixed))!=3 or any(x not in h for x in fixed) or group is not None and (group not in h or group in fixed) or not isinstance(features,list) or not 1<=len(features)<=12 or len(set(features))!=len(features) or any(f not in h or f in fixed+[group] for f in features): raise ValueError('invalid columns')
    if type(support) is not int or not 2<=support<=5000 or type(cap) not in (int,float) or not 0<=cap<=1e9 or type(penalty) not in (int,float) or not 0<=penalty<=1 or type(depth) is not int or depth not in (1,2): raise ValueError('invalid settings')
    by={k:[] for k in ('discovery','fit','test')}; groups={}; excluded=0; excluded_dev=0; test_rows=0
    for i,raw in enumerate(records[1:],1):
        row=dict(zip(h,raw)); part=row[c['split']].strip(SPACE).lower()
        if part not in by: raise ValueError('invalid partition')
        if group is not None:
            key=row[group].strip(SPACE)
            if not key or key in groups and groups[key]!=part: raise ValueError('group leakage')
            groups[key]=part
        if part=='test': test_rows+=1
        t,p=numeric(row[c['truth']]),numeric(row[c['prediction']])
        if t is None or p is None:
            excluded+=1; excluded_dev+=part!='test'; continue
        by[part].append((i,row,t,p))
    if len(by['discovery'])<2*support or len(by['fit'])<support or not by['test']: raise ValueError('insufficient rows')
    counts={'total':len(records)-1,'excludedDevelopment':excluded_dev,'discovery':len(by['discovery']),'fit':len(by['fit']),'testRows':test_rows}
    if not same(counts,plan['counts']): raise ValueError('partition mismatch')
    rule=plan['rule']
    if rule is not None:
        if not isinstance(rule,list) or not 1<=len(rule)<=depth or len({a['field'] for a in rule})!=len(rule): raise ValueError('invalid rule')
        for a in rule:
            v=a['value']; op=a['op']
            if set(a)!= {'field','op','value'} or a['field'] not in features or op not in ('eq','le','gt') or (op=='eq' and not isinstance(v,str)) or (op!='eq' and (type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e9)): raise ValueError('invalid condition')
    def member(row):
        if not rule:return False
        for a in rule:
            v=row[a['field']]; op=a['op']; t=a['value']
            if op=='eq':
                if not v.strip(SPACE) or v!=t:return False
            else:
                q=numeric(v)
                if q is None or not (q<=t if op=='le' else q>t):return False
        return True
    if rule:
        a,b=[],[]
        for _,row,t,p in by['discovery']:(a if member(row) else b).append(abs(p-t))
        n,m=len(a),len(b)
        if min(n,m)<support:raise ValueError('discovery support')
        mae,other=sum(a)/n,sum(b)/m; coverage=n/(n+m); score=(mae-other)*math.sqrt(coverage)-penalty*(sum(a)+sum(b))/(n+m)*(len(rule)-1)
        ds={'n':n,'rest':m,'coverage':coverage,'mae':mae,'complementMAE':other,'excess':mae-other}
        if score<=0 or not same(ds,plan['discovery']) or not same(score,plan['discoveryScore']):raise ValueError('discovery statistics mismatch')
    elif plan['discovery'] is not None or plan['discoveryScore'] is not None:raise ValueError('unexpected discovery statistics')
    local=[t-p for _,row,t,p in by['fit'] if member(row)]; clip=lambda x:max(-cap,min(cap,x))
    offset=clip(statistics.median(local)) if len(local)>=support else 0; global_offset=clip(statistics.median(t-p for _,_,t,p in by['fit']))
    status='no-rule' if rule is None else 'insufficient-fit' if len(local)<support else 'fitted'
    if not same(len(local),plan['fitSupport']) or not same(offset,plan['localOffset']) or not same(global_offset,plan['globalOffset']) or status!=plan['status']:raise ValueError('fitted intervention mismatch')
    rows=[]
    for i,row,t,p in by['test']:
        m=member(row); l=p+(offset if m else 0); g=p+global_offset
        rows.append({'id':i,'member':m,'truth':t,'prediction':p,'local':l,'global':g,'before':abs(p-t),'after':abs(l-t),'globalLoss':abs(g-t)})
    def stats(rs):
        n=len(rs)
        if not n:return {'n':0,'baseline':None,'local':None,'global':None,'gain':None,'worsened':0,'improved':0,'unchanged':0,'meanIntervention':None}
        a=sum(r['before'] for r in rs)/n;b=sum(r['after'] for r in rs)/n
        return {'n':n,'baseline':a,'local':b,'global':sum(r['globalLoss'] for r in rs)/n,'gain':a-b,'worsened':sum(r['after']>r['before'] for r in rs),'improved':sum(r['after']<r['before'] for r in rs),'unchanged':sum(r['after']==r['before'] for r in rs),'meanIntervention':sum(abs(r['local']-r['prediction']) for r in rs)/n}
    expected={'schema':'fa-correction-result-1','counts':{'total':len(records)-1,'excluded':excluded,'testRows':test_rows,**{k:len(v) for k,v in by.items()}},'overall':stats(rows),'subgroup':stats([r for r in rows if r['member']]),'complement':stats([r for r in rows if not r['member']]),'rows':rows}
    if not same(expected,r['result']):raise ValueError('final test replay mismatch')
    return {'verified':True,'scope':'frozen rule, fitted offsets, all test rows and metrics; not candidate search completeness or data provenance','overall':expected['overall']}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--verify',required=True,type=Path);args=parser.parse_args()
    try:
        if args.verify.stat().st_size>8_000_000:raise ValueError('report too large')
        out=replay(json.loads(args.verify.read_text(encoding='utf-8')))
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError,OSError,csv.Error) as e:
        print(json.dumps({'verified':False,'error':str(e)}));return 1
    print(json.dumps(out));return 0


if __name__=='__main__':raise SystemExit(main())
