"""Versioned, deterministic research proposals over trusted existing engines.

No generated code, dynamic imports, network, or automatic publication.
"""
import argparse
import json
from pathlib import Path
from . import boundary2d, boundarynd, compare, counterexamples

SCHEMA = 'fa-research-proposal-1'
REPORT = 'fa-research-report-1'
DEFAULTS = {
    'highdim-budget': {'settings': {'model': 'sphere', 'dimension': 4, 'depth': 5}, 'values': [65,257,1025,4097]},
    'boundary-budget': {'settings': {'model': 'euler', 'depth': 8}, 'values': [65, 257, 1025, 4097]},
    'counterexample-budget': {'settings': {'claim': 'degree-connected', 'max_n': 6, 'mode': 'minimum'}, 'values': [100, 1000, 4000, 10000]},
    'comparison-tolerance': {'settings': {'a': 'euler', 'b': 'rk4', 'solve_cost': 4}, 'values': [1000, 10000, 50000, 100000]},
}


def proposal(template):
    if template not in DEFAULTS:
        raise ValueError('Unknown research template')
    return {'schema': SCHEMA, 'template': template, **json.loads(json.dumps(DEFAULTS[template]))}


def integer(x, lo, hi):
    return type(x) is int and lo <= x <= hi


def validate(p):
    if not isinstance(p, dict) or set(p) != {'schema', 'template', 'settings', 'values'} or p['schema'] != SCHEMA or not isinstance(p['template'], str) or p['template'] not in DEFAULTS:
        raise ValueError('Invalid proposal schema or template')
    t, s, v = p['template'], p['settings'], p['values']
    if not isinstance(s, dict) or set(s) != set(DEFAULTS[t]['settings']):
        raise ValueError('Unexpected settings')
    if not isinstance(v, list) or not 2 <= len(v) <= 5 or not all(integer(x, 1, 1000000) for x in v) or any(a >= b for a, b in zip(v, v[1:])):
        raise ValueError('Use 2–5 strictly increasing positive integers')
    if t == 'highdim-budget':
        ok = s['model'] in ('sphere','plane') and integer(s['dimension'],2,8) and integer(s['depth'],1,6) and v[-1] <= 4097
    elif t == 'boundary-budget':
        ok = s['model'] in ('euler', 'disk') and integer(s['depth'], 0, 10) and v[-1] <= 4097
    elif t == 'counterexample-budget':
        ok = s['claim'] in counterexamples.CLAIMS and integer(s['max_n'], 1, 2 if s['claim'] == 'zero-product' else 6) and s['mode'] in ('minimum', 'shrink') and v[-1] <= 10000
    else:
        ok = s['a'] in compare.METHODS and s['b'] in compare.METHODS and s['a'] != s['b'] and integer(s['solve_cost'], 1, 16)
    if not ok:
        raise ValueError('Settings outside the approved range')
    return p


def check(name, passed):
    return {'id': name, 'passed': bool(passed)}


def nondecreasing(xs):
    return all(a <= b for a, b in zip(xs, xs[1:]))


def run(p):
    p = json.loads(json.dumps(validate(p), allow_nan=False))
    t, s, values = p['template'], p['settings'], p['values']
    runs, checks = [], []
    if t == 'highdim-budget':
        for value in values:
            r = boundarynd.explore(s['model'],s['dimension'],s['depth'],value)
            runs.append({'value':value, **r})
        checks = [check('budget', all(r['evaluations'] <= r['value'] for r in runs)),
                  check('partition', all(sum(r['areas'].values()) == r['denominator'] for r in runs)),
                  check('nested-certification', all(nondecreasing([r['areas'][k] for r in runs]) for k in ('reliable','failure')))]
        scope = 'exact-dyadic-highdim-polynomials'
    elif t == 'boundary-budget':
        for value in values:
            r = boundary2d.explore(s['model'], depth=s['depth'], budget=value)
            runs.append({'value': value, 'evaluations': r['evaluations'], 'denominator': r['n']**2, 'areas': r['areas']})
        checks = [check('budget', all(r['evaluations'] <= r['value'] for r in runs)),
                  check('partition', all(sum(r['areas'].values()) == r['denominator'] for r in runs)),
                  check('nested-certification', all(nondecreasing([r['areas'][k] for r in runs]) for k in ('reliable', 'failure')))]
        scope = 'exact-registered-models'
    elif t == 'counterexample-budget':
        for value in values:
            r = counterexamples.search(s['claim'], s['max_n'], value, s['mode'])
            runs.append({'value': value, 'evidence': r})
        found = [r['evidence']['witness'] is not None for r in runs]
        checks = [check('budget', all(r['evidence']['searched'] + r['evidence']['shrink_trials'] <= r['value'] for r in runs)),
                  check('witness', all(r['evidence']['witness'] is None or counterexamples.evaluate(s['claim'], r['evidence']['witness'])['counterexample'] for r in runs)),
                  check('persistent-discovery', nondecreasing(found)),
                  check('minimum-consistency', s['mode'] != 'minimum' or len({json.dumps(r['evidence']['witness'], sort_keys=True) for r in runs if r['evidence']['witness'] is not None}) <= 1)]
        scope = 'finite-registered-objects'
    else:
        for value in values:
            r = compare.compare(s['a'], s['b'], value / 1000000, s['solve_cost'])
            runs.append({'value': value, 'counts': r['counts'], 'summary': r['summary'], 'frontier': r['frontier']})
        checks = [check('partition', all(sum(r['counts'].values()) == compare.GRID**2 for r in runs)),
                  check('nested-coverage', all(nondecreasing([r['summary'][m]['reliable'] for r in runs]) for m in compare.METHODS)),
                  check('fixed-cost-stability', all(len({(r['summary'][m]['cost'],r['summary'][m]['stable']) for r in runs}) == 1 for m in compare.METHODS))]
        scope = 'sampled-scalar-ode-grid'
    return {'schema': REPORT, 'proposal': p, 'scope': scope, 'runs': runs, 'checks': checks,
            'status': 'awaiting-human-review' if all(c['passed'] for c in checks) else 'check-failed'}


def verify(report):
    try:
        expected = run(report['proposal'])
        return json.dumps(report, sort_keys=True, separators=(',', ':'), allow_nan=False) == json.dumps(expected, sort_keys=True, separators=(',', ':'), allow_nan=False)
    except (KeyError, TypeError, ValueError, OverflowError):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--template', choices=DEFAULTS)
    group.add_argument('--proposal', type=Path)
    group.add_argument('--verify', type=Path)
    parser.add_argument('--proposal-only', action='store_true')
    args = parser.parse_args()
    if args.verify:
        ok = verify(json.loads(args.verify.read_text(encoding='utf-8')))
        print(json.dumps({'verified': ok})); raise SystemExit(0 if ok else 1)
    p = proposal(args.template) if args.template else json.loads(args.proposal.read_text(encoding='utf-8'))
    print(json.dumps(validate(p) if args.proposal_only else run(p), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
