"""Exact dyadic box certification on [0,1]^d for two monotone polynomials."""
from collections import deque


def explore(model, dimension, depth, budget):
    if model not in ('sphere', 'plane') or any(type(v) is not int for v in (dimension, depth, budget)) or not (2 <= dimension <= 8 and 1 <= depth <= 6 and 1 <= budget <= 4097):
        raise ValueError('Invalid high-dimensional settings')
    n = 2**depth
    denominator = n**dimension
    queue = deque()
    areas = dict(reliable=0, failure=0, unknown=0)
    evaluations = 0

    def evaluate(lo, hi, volume):
        nonlocal evaluations
        evaluations += 1
        if model == 'sphere':
            a, b = (4*sum(x*x for x in z)-dimension*n*n for z in (lo, hi))
        else:
            a, b = (2*sum(z)-dimension*n for z in (lo, hi))
        if b < 0:
            areas['reliable'] += volume
        elif a > 0:
            areas['failure'] += volume
        else:
            areas['unknown'] += volume
            if max(y-x for x,y in zip(lo,hi)) > 1:
                queue.append((lo,hi,volume))
    evaluate([0]*dimension,[n]*dimension,denominator)
    while queue and evaluations+2 <= budget:
        lo, hi, volume = queue.popleft()
        axis = max(range(dimension), key=lambda i: hi[i]-lo[i])
        mid = (lo[axis]+hi[axis])//2
        left, right = hi.copy(), lo.copy()
        left[axis] = right[axis] = mid
        areas['unknown'] -= volume
        evaluate(lo,left,volume//2)
        evaluate(right,hi,volume//2)
    return {'evaluations':evaluations,'denominator':denominator,'areas':areas}
