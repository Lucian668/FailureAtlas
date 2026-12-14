"""Command line and deterministic static site data exporter."""
from __future__ import annotations
import argparse, json, sys
from dataclasses import fields
from pathlib import Path
from . import __version__
from .search import euler_boundary, minimum_coin_counterexample
from .experiments import EXPERIMENTS, REGISTRY, run_experiment, phase_map


def build_atlas():
    data=[]
    for e in EXPERIMENTS:
        meta={f.name:getattr(e,f.name) for f in fields(e) if f.name!='run'}
        data.append({**meta,'results':[run_experiment(e.id,v) for v in e.values]})
    return {'schema_version':'1.0.0','version':__version__,'experiments':data,'phase_map':phase_map()}


def canonical(data):return json.dumps(data,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':'))+'\n'


def main(argv=None):
    parser=argparse.ArgumentParser(prog='failureatlas'); parser.add_argument('--version',action='version',version=__version__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('list'); run=sub.add_parser('run');run.add_argument('id');run.add_argument('--value',type=float)
    b=sub.add_parser('boundary');b.add_argument('--lambda',dest='lam',type=float,default=2);b.add_argument('--lo',type=float,default=.1);b.add_argument('--hi',type=float,default=1.9);b.add_argument('--tolerance',type=float,default=1e-6);b.add_argument('--grid',type=int,default=15);b.add_argument('--budget',type=int,default=128)
    c=sub.add_parser('counterexample');c.add_argument('--coins',type=int,nargs='+',default=[1,3,4]);c.add_argument('--max-amount',type=int,default=1000)
    for name in ('build','verify'):
        p=sub.add_parser(name);p.add_argument('--output',type=Path,default=Path('website/assets/atlas.json'))
    args=parser.parse_args(argv)
    if args.command=='list':
        for e in EXPERIMENTS: print(f'{e.id}\t{e.title}')
    elif args.command=='run':
        try:
            value=args.value if args.value is not None else REGISTRY[args.id].default
            print(json.dumps(run_experiment(args.id,value),ensure_ascii=False,allow_nan=False,indent=2))
        except (ValueError,KeyError) as exc: parser.error(str(exc))
    elif args.command in ('boundary','counterexample'):
        try:
            result=euler_boundary(args.lam,lo=args.lo,hi=args.hi,tolerance=args.tolerance,grid=args.grid,budget=args.budget) if args.command=='boundary' else minimum_coin_counterexample(args.coins,args.max_amount)
            print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))
        except ValueError as exc:parser.error(str(exc))
    elif args.command=='build':
        args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(canonical(build_atlas()),encoding='utf-8');print(f'Built {len(EXPERIMENTS)} experiments: {args.output}')
    else:
        if not args.output.is_file() or args.output.read_text(encoding='utf-8')!=canonical(build_atlas()):
            print('Atlas missing or differs from freshly generated results.',file=sys.stderr);return 1
        print(f'Verified {len(EXPERIMENTS)} experiments against generated data.')
    return 0

if __name__=='__main__':raise SystemExit(main())
