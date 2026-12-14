"""Deterministic finite counterexample search, with explicit evidence scope.

Graph candidates are labelled simple undirected graphs; matrices are integer
square pairs with entries in {-1,0,1}. No floating-point predicate is used.
"""
import argparse
import json
from functools import lru_cache
from itertools import combinations

CLAIMS = ("degree-connected", "even-hamiltonian", "zero-product")
IDS = dict(zip(CLAIMS, ("FA-GRA-0001", "FA-GRA-0002", "FA-MAT-0001")))


def graph_facts(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen, todo = {0}, [0]
    while todo:
        for b in adj[todo.pop()] - seen:
            seen.add(b)
            todo.append(b)
    def cycle(v, visited):
        if len(visited) == n:
            return 0 in adj[v]
        return any(cycle(w, visited | {w}) for w in adj[v] - visited)
    return {"degrees": [len(a) for a in adj], "connected": len(seen) == n,
            "hamiltonian": n >= 3 and cycle(0, {0})}


def multiply(a, b, n):
    return [sum(a[i*n+k]*b[k*n+j] for k in range(n))
            for i in range(n) for j in range(n)]


def evaluate(claim, obj):
    """Validate a witness structurally and compute P, Q independently of search."""
    if claim not in CLAIMS or not isinstance(obj, dict):
        raise ValueError("Unknown claim or invalid object")
    n = obj.get("n")
    if type(n) is not int or not 1 <= n <= (2 if claim == "zero-product" else 6):
        raise ValueError("Object size outside the supported domain")
    if claim == "zero-product":
        a, b = obj.get("a"), obj.get("b")
        if not all(isinstance(v, list) and len(v) == n*n and all(type(x) is int and -1 <= x <= 1 for x in v) for v in (a, b)):
            raise ValueError("Invalid matrix entries")
        ab, ba = multiply(a, b, n), multiply(b, a, n)
        facts = {"ab": ab, "ba": ba}
        premise, conclusion = not any(ab), not any(ba)
    else:
        edges = obj.get("edges")
        if not isinstance(edges, list) or any(not isinstance(e, list) or len(e) != 2 or any(type(v) is not int for v in e) or not 0 <= e[0] < e[1] < n for e in edges) or len({tuple(e) for e in edges}) != len(edges):
            raise ValueError("Invalid simple graph")
        facts = graph_facts(n, edges)
        if claim == "degree-connected":
            premise, conclusion = min(facts["degrees"]) >= 2, facts["connected"]
        else:
            premise = n >= 3 and facts["connected"] and all(d % 2 == 0 for d in facts["degrees"])
            conclusion = facts["hamiltonian"]
    return {"premise": premise, "conclusion": conclusion,
            "counterexample": premise and not conclusion, "facts": facts}


def complexity(obj):
    return [obj["n"], len(obj["edges"]) if "edges" in obj else sum(x != 0 for x in obj["a"] + obj["b"])]


@lru_cache(maxsize=16)
def codes(base, length, dense):
    # Integer code uses least significant digit first. Density is secondary to n.
    def weight(code):
        if base == 2:
            return code.bit_count()
        count = 0
        for _ in range(length):
            count += code % 3 != 0
            code //= 3
        return count
    return tuple(sorted(range(base**length), key=lambda c: ((-1 if dense else 1)*weight(c), c)))


def candidates(claim, max_n, dense=False):
    for n in range(1, max_n+1):
        if claim == "zero-product":
            length = 2*n*n
            for code in codes(3, length, dense):
                digits = []
                for _ in range(length):
                    digits.append((0, -1, 1)[code % 3])
                    code //= 3
                yield {"n": n, "a": digits[:n*n], "b": digits[n*n:]}
        else:
            pairs = list(combinations(range(n), 2))
            for mask in codes(2, len(pairs), dense):
                yield {"n": n, "edges": [list(e) for i, e in enumerate(pairs) if mask >> i & 1]}


def reductions(obj):
    n = obj["n"]
    if "edges" in obj:
        if n > 1:
            for v in range(n):
                yield {"n": n-1, "edges": [[a-(a>v), b-(b>v)] for a,b in obj["edges"] if v not in (a,b)]}
        for i in range(len(obj["edges"])):
            yield {"n": n, "edges": obj["edges"][:i]+obj["edges"][i+1:]}
    else:
        # Zero one or two entries, allowing cancellation pairs to disappear.
        positions = [(k,i) for k in ("a", "b") for i,v in enumerate(obj[k]) if v]
        for count in (1,2):
            for chosen in combinations(positions, count):
                smaller = {"n": n, "a": obj["a"][:], "b": obj["b"][:]}
                for k,i in chosen:
                    smaller[k][i] = 0
                yield smaller


def search(claim, max_n, budget=40000, mode="minimum"):
    """Search in size/density order or dense-first with greedy witness shrinking.

    Budget counts predicate evaluations, including unsuccessful shrink trials.
    Minimum is global only within the specified finite domain and ordering.
    """
    if claim not in CLAIMS or type(max_n) is not int or not 1 <= max_n <= (2 if claim == "zero-product" else 6) or type(budget) is not int or not 1 <= budget <= 40000 or mode not in ("minimum", "shrink"):
        raise ValueError("Invalid claim, size, budget or mode")
    domain_size = sum(3**(2*n*n) if claim == "zero-product" else 2**(n*(n-1)//2) for n in range(1, max_n+1))
    result = {"schema_version": "1.0.0", "experiment": IDS[claim], "claim": claim,
              "max_n": max_n, "budget": budget, "mode": mode, "domain_size": domain_size,
              "searched": 0, "shrink_trials": 0, "status": "exhausted", "minimal": False,
              "locally_irreducible": False, "witness": None, "verification": None, "trace": []}
    for obj in candidates(claim, max_n, dense=mode == "shrink"):
        if result["searched"] >= budget:
            result["status"] = "budget"
            break
        result["searched"] += 1
        proof = evaluate(claim, obj)
        if proof["counterexample"]:
            result.update(status="found", witness=obj, verification=proof, minimal=mode == "minimum", trace=[obj])
            break
    if result["witness"] is not None and mode == "shrink":
        while True:
            changed = False
            for smaller in reductions(result["witness"]):
                if result["searched"] + result["shrink_trials"] >= budget:
                    return result
                result["shrink_trials"] += 1
                proof = evaluate(claim, smaller)
                if proof["counterexample"]:
                    result.update(witness=smaller, verification=proof)
                    result["trace"].append(smaller)
                    changed = True
                    break
            if not changed:
                result["locally_irreducible"] = True
                break
    return result


def verify_report(report):
    """Replay the declared deterministic search; reject changed evidence fields."""
    if not isinstance(report, dict):
        return False
    try:
        expected = search(report["claim"], report["max_n"], report["budget"], report["mode"])
    except (KeyError, ValueError, TypeError):
        return False
    # Canonical JSON comparison distinguishes bools and integers, unlike ==.
    return json.dumps(report, sort_keys=True, separators=(",", ":")) == json.dumps(expected, sort_keys=True, separators=(",", ":"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claim", choices=CLAIMS)
    parser.add_argument("--max-n", type=int)
    parser.add_argument("--budget", type=int, default=40000)
    parser.add_argument("--mode", choices=("minimum", "shrink"), default="minimum")
    parser.add_argument("--verify", metavar="JSON", help="Replay an exported report instead of searching")
    args = parser.parse_args()
    if args.verify:
        with open(args.verify, encoding="utf-8") as f:
            ok = verify_report(json.load(f))
        print(json.dumps({"verified": ok}))
        raise SystemExit(0 if ok else 1)
    if args.claim is None or args.max_n is None:
        parser.error("--claim and --max-n are required for search")
    print(json.dumps(search(args.claim, args.max_n, args.budget, args.mode), ensure_ascii=False))


if __name__ == "__main__":
    main()
