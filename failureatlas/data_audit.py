"""Independent replay of frozen subgroup statistics (not an independent search).

Never execute imported code. A positive holdout contrast is descriptive evidence,
not a significance test, a causal estimate, or proof of independent sampling.
"""
import argparse
import csv
import io
import json
import math
import re
import statistics
from pathlib import Path

NUMBER = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
SPACE = "\u0009\u000a\u000b\u000c\u000d\u0020\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"


def numeric(value):
    value = value.strip(SPACE)
    if not NUMBER.fullmatch(value):
        return None
    v = float(value)
    return v if math.isfinite(v) and abs(v) <= 1e9 else None


def _same(a, b):
    if type(a) is dict and type(b) is dict:
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        return type(b) in (int, float) and math.isclose(a, b, rel_tol=1e-11, abs_tol=1e-6)
    return type(a) is type(b) and a == b


def replay(report):
    """Recompute eligible rows, seeded/frozen partitions, global and reported rule metrics.

    Raises ValueError for invalid inputs or inconsistent statistics. The browser
    verifier additionally re-runs the entire candidate search. This implementation
    checks the frozen selected rules, not all omitted candidates or ranking optimality.
    """
    if report.get('schema') != 'fa-data-report-1':
        raise ValueError('invalid report schema')
    text, delimiter, result = report['text'], report['delimiter'], report['result']
    if not isinstance(text, str) or len(text.encode('utf-16-le')) // 2 > 1_000_000 or delimiter not in (',', '\t') or result.get('schema') != 'fa-data-result-1':
        raise ValueError('invalid data report')
    records = [r for r in csv.reader(io.StringIO(text.removeprefix('\ufeff'), newline=''), delimiter=delimiter, strict=True) if any(v != '' for v in r)]
    if not 2 <= len(records) <= 10001:
        raise ValueError('invalid row count')
    h = [v.strip(SPACE) for v in records[0]]
    if not 2 <= len(h) <= 32 or len(set(h)) != len(h) or any(not v or len(v)>100 for v in h) or h != result['headers'] or any(len(r) != len(h) for r in records[1:]):
        raise ValueError('invalid columns')
    c = result['config']; truth, pred, split, features = c['truth'], c['prediction'], c['split'], c['features']
    if truth == pred or truth not in h or pred not in h or (split is not None and (split not in h or split in (truth,pred))) or not isinstance(features, list) or not 1<=len(features)<=12 or len(set(features))!=len(features) or any(f not in h or f in (truth,pred,split) for f in features):
        raise ValueError('invalid configuration')
    seed, support, penalty, depth = (c[k] for k in ('seed','minSupport','penalty','depth'))
    if type(seed) is not int or not 0 <= seed <= 2**32-1 or type(support) is not int or not 2<=support<=5000 or type(penalty) not in (int,float) or not 0<=penalty<=1 or type(depth) is not int or depth not in (1,2):
        raise ValueError('invalid search configuration')
    rows = []
    for raw in records[1:]:
        row = dict(zip(h, raw)); t,p = numeric(row[truth]), numeric(row[pred])
        if t is None or p is None:
            continue
        part = row[split].strip(SPACE).lower() if split is not None else None
        if split is not None and part not in ('discovery','validation'):
            raise ValueError('invalid explicit partition')
        rows.append((row,p-t,part))
    if split is None:
        state=seed; idx=list(range(len(rows)))
        for i in range(len(idx)-1,0,-1):
            state=(1664525*state+1013904223)&0xffffffff; j=state%(i+1); idx[i],idx[j]=idx[j],idx[i]
        first=set(idx[:len(rows)*3//5]); rows=[(r,e,'discovery' if i in first else 'validation') for i,(r,e,_) in enumerate(rows)]
    partitions={k:[(r,e) for r,e,p in rows if p==k] for k in ('discovery','validation')}
    if len(partitions['discovery'])<2*support or not partitions['validation']:
        raise ValueError('insufficient data')
    counts={'total':len(records)-1,'eligible':len(rows),'excluded':len(records)-1-len(rows),**{k:len(v) for k,v in partitions.items()}}
    def metrics(data):
        n=len(data); e=[v for _,v in data]
        return {'n':n,'mae':sum(map(abs,e))/n,'rmse':math.sqrt(sum(x*x for x in e)/n),'bias':sum(e)/n,'medianAE':statistics.median(map(abs,e))}
    metrics_by_part={k:metrics(v) for k,v in partitions.items()}
    if not _same(counts,result['counts']) or not _same(metrics_by_part,result['metrics']):
        raise ValueError('global statistics mismatch')
    groups=result['groups']
    if not isinstance(groups,list) or len(groups)>10:
        raise ValueError('invalid group list')
    def match(row, rule):
        for a in rule:
            val=row[a['field']]; op=a['op']; threshold=a['value']
            if op=='eq':
                if not val.strip(SPACE) or val!=threshold: return False
            else:
                v=numeric(val)
                if v is None or not (v<=threshold if op=='le' else v>threshold): return False
        return True
    def contrast(data,rule):
        yes,no=[],[]
        for row,e in data:
            (yes if match(row,rule) else no).append(abs(e))
        n,m=len(yes),len(no); ma=sum(yes)/n if n else None; mb=sum(no)/m if m else None
        return {'n':n,'rest':m,'coverage':n/(n+m),'mae':ma,'complementMAE':mb,'excess':ma-mb if n and m else None}
    previous=math.inf
    for g in groups:
        rule=g['rule']
        if not isinstance(rule,list) or not 1<=len(rule)<=depth or len({a['field'] for a in rule})!=len(rule):
            raise ValueError('invalid rule')
        for a in rule:
            op,val=a['op'],a['value']
            if a['field'] not in features or op not in ('eq','le','gt') or (op=='eq' and not isinstance(val,str)) or (op!='eq' and (type(val) not in (int,float) or not math.isfinite(val) or abs(val)>1e9)):
                raise ValueError('invalid condition')
        d,v=(contrast(partitions[k],rule) for k in ('discovery','validation'))
        if min(d['n'],d['rest'])<support or d['excess']<=0:
            raise ValueError('invalid discovery support or contrast')
        score=d['excess']*math.sqrt(d['coverage'])-penalty*metrics_by_part['discovery']['mae']*(len(rule)-1)
        status='insufficient' if min(v['n'],v['rest'])<support else ('positive' if v['excess']>0 else 'not-positive')
        if score<=0 or score>previous+1e-6 or not _same(score,g['score']) or status!=g['status'] or not _same(d,g['discovery']) or not _same(v,g['validation']):
            raise ValueError('frozen subgroup statistics mismatch')
        previous=score
    return {'verified':True,'scope':'frozen-rule statistics, partitions and scores; not candidate-search completeness or scientific validity','groups':len(groups),'counts':counts}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--verify',required=True,type=Path);args=parser.parse_args()
    try:
        if args.verify.stat().st_size>8_000_000: raise ValueError('report too large')
        result=replay(json.loads(args.verify.read_text(encoding='utf-8')))
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError,OSError,csv.Error) as e:
        print(json.dumps({'verified':False,'error':str(e)}));return 1
    print(json.dumps(result));return 0


if __name__=='__main__':
    raise SystemExit(main())
