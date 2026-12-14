"""Independent verification of captured output comparisons. Never execute imported source."""
import argparse
import json
import math
import re
from pathlib import Path

SPACE = r"[\u0009-\u000d\u0020\u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff]+"
NUM = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z")
LANG = {"javascript": "browser AsyncFunction", "typescript": "TypeScript 5.8.3 transpileModule", "python": "Pyodide 0.27.7"}
STATUSES = {"ok", "runtime", "compile", "output-limit", "unavailable", "timeout", "oracle-error"}


def text_ok(s):
    return isinstance(s, str) and len(s.encode("utf-16-le", errors="surrogatepass")) // 2 <= 65536


def finite_number(x):
    try:
        return type(x) in (int, float) and math.isfinite(x)
    except OverflowError:
        return False


def tokens(s):
    return [v for v in re.split(SPACE, s) if v]


def matches(actual, expected, mode, atol=1e-9, rtol=1e-6):
    if mode == "exact":
        norm = lambda s: s.replace("\r\n", "\n").replace("\r", "\n")
        return norm(actual) == norm(expected)
    a, b = tokens(actual), tokens(expected)
    if len(a) != len(b):
        return False
    if mode == "tokens":
        return a == b
    if mode != "numeric":
        raise ValueError("Unknown comparison mode")
    for x, y in zip(a, b):
        if not NUM.fullmatch(x) or not NUM.fullmatch(y):
            return False
        x, y = float(x), float(y)
        if not math.isfinite(x) or not math.isfinite(y) or abs(x-y) > atol+rtol*abs(y):
            return False
    return True


def verify_report(report):
    """Validate captured results and verdicts, not source execution or reference correctness."""
    try:
        if report["schema"] != "fa-code-report-1":
            return False
        s, rows = report["suite"], report["results"]
        lang, mode, cmp = s["language"], s["mode"], s["comparison"]
        if (s["schema"] != "fa-code-suite-1" or lang not in LANG or report["runtime"] != LANG[lang]
                or mode not in ("expected", "reference") or cmp not in ("exact", "tokens", "numeric")
                or not text_ok(s["source"]) or not text_ok(s["reference"])
                or type(s["timeout"]) is not int or not 200 <= s["timeout"] <= 5000
                or not finite_number(s["atol"]) or not 0 <= s["atol"] <= 1e6
                or not finite_number(s["rtol"]) or not 0 <= s["rtol"] <= 1):
            return False
        cases = s["cases"]
        if not isinstance(cases, list) or not 1 <= len(cases) <= (8 if lang == "python" else 24) or not isinstance(rows, list) or len(rows)>len(cases):
            return False
        if type(report["complete"]) is not bool or type(report["cancelled"]) is not bool or report["complete"] != (len(rows)==len(cases) and not report["cancelled"]):
            return False
        if any(not text_ok(c["input"]) or not text_ok(c["expected"]) or type(c["check"]) is not bool for c in cases):
            return False
        for i, (r,c) in enumerate(zip(rows,cases),1):
            if (type(r["index"]) is not int or r["index"]!=i or r["input"]!=c["input"] or r["status"] not in STATUSES
                    or not text_ok(r["stdout"]) or not text_ok(r["stderr"]) or not text_ok(r["expected"])
                    or type(r["check"]) is not bool or not finite_number(r["duration"]) or r["duration"]<0):
                return False
            if mode=="expected":
                if r["expected"]!=c["expected"] or r["check"]!=c["check"] or r["status"]=="oracle-error":
                    return False
            elif r["status"]=="oracle-error":
                if not r.get("oracleError"):
                    return False
            elif not r["check"]:
                return False
            verdict=r["status"] if r["status"]!="ok" else ("unjudged" if not r["check"] else ("pass" if matches(r["stdout"],r["expected"],cmp,s["atol"],s["rtol"]) else "wrong"))
            if r["verdict"]!=verdict:
                return False
        return True
    except (KeyError, TypeError, ValueError, OverflowError, AttributeError):
        return False


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", required=True, type=Path)
    args=parser.parse_args()
    try:
        if args.verify.stat().st_size>15_000_000:
            raise ValueError("Report exceeds verification limit")
        valid=verify_report(json.loads(args.verify.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        valid=False
    print(json.dumps({"verified_output_comparisons":valid,"source_executed":False}))
    raise SystemExit(0 if valid else 1)


if __name__ == "__main__":
    main()
