"""Independent population reference for the Stage 07 synthetic ML experiments."""
from fractions import Fraction
from math import comb, sqrt, exp, log, log1p, isfinite
import argparse
import json


def dimension(d: int) -> dict:
    if type(d) is not int or not 0 <= d <= 256:
        raise ValueError('d must be an integer in [0,256]')
    # Count all ordered pairs of noise mismatch patterns exactly.
    counts = [comb(d, k) for k in range(d + 1)]
    total = 4 ** d
    strict = sum(counts[y] * sum(counts[:y+1]) for y in range(d+1))
    ties = sum(counts[y] * counts[y+1] for y in range(d))
    return {'dimension': d, 'accuracy': float(Fraction(2*strict+ties, 2*total)),
            'tie': float(Fraction(ties, total)), 'mean': d/2, 'sd': sqrt(d)/2,
            'cv': 1/sqrt(d) if d else None, 'pmf': [float(Fraction(c, 2**d)) for c in counts]}


def shift(train: float, test: float) -> dict:
    if not all(isfinite(x) and 0 <= x <= 1 for x in (train, test)):
        raise ValueError('probability outside [0,1]')
    signal = .75
    # Evaluate the two candidates; the first wins ties.
    candidates = [('signal', signal, signal), ('shortcut', train, test)]
    name, train_acc, test_acc = max(candidates, key=lambda x:x[1])
    return dict(train=train, test=test, signal=signal, selected=name,
                trainAccuracy=train_acc, testAccuracy=test_acc, invariantAccuracy=signal)


def calibration(scale: float, temp: float) -> dict:
    if not all(isfinite(x) and .25 <= x <= 4 for x in (scale, temp)):
        raise ValueError('scale and temperature must be in [.25,4]')
    groups = []
    for p,w in zip((.60,.75,.90),(.25,.5,.25)):
        q = 1/(1+exp(-scale/temp*log(p/(1-p))))
        groups.append(dict(truth=p, weight=w, confidence=q))
    # Brier decomposition into irreducible variance plus squared probability bias.
    accuracy = sum(g['weight']*g['truth'] for g in groups)
    brier = sum(g['weight']*(g['truth']*(1-g['truth'])+(g['confidence']-g['truth'])**2) for g in groups)
    # Stable Bernoulli log loss from the positive logit, avoiding cancellation at q≈1.
    nll = sum(g['weight']*((1-g['truth'])*z+log1p(exp(-z)))
              for g in groups for z in [scale/temp*log(g['truth']/(1-g['truth']))])
    gap = sum(g['weight']*abs(g['confidence']-g['truth']) for g in groups)
    return dict(scale=scale,temp=temp,groups=groups,accuracy=accuracy,brier=brier,nll=nll,gap=gap)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest='model',required=True)
    p=subs.add_parser('dimension');p.add_argument('--d',type=int,default=32)
    p=subs.add_parser('shift');p.add_argument('--train',type=float,default=.95);p.add_argument('--test',type=float,default=.1)
    p=subs.add_parser('calibration');p.add_argument('--scale',type=float,default=2);p.add_argument('--temp',type=float,default=1)
    args=vars(parser.parse_args());model=args.pop('model')
    print(json.dumps({'dimension':dimension,'shift':shift,'calibration':calibration}[model](**args),allow_nan=False,indent=2))


if __name__=='__main__':main()
