"""Exact 95 percent intervals for the round 2 counts, and a check that the sealed files are unchanged.
Integers and exact fractions only. Usage: round2_intervals.py <root> <seal.json> <result.json> [...]"""
import json, sys, os
from fractions import Fraction as F
from math import comb
import blake3

root, seal = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))


def tail_ge(k, n, p):
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def bound(k, n, lower):
    """Clopper-Pearson bound, in tenths of a percent, by bisection on exact fractions."""
    if lower and k == 0:
        return 0
    if not lower and k == n:
        return 1000
    lo, hi = 0, 100000
    while hi - lo > 1:
        mid = (lo + hi) // 2
        p = F(mid, 100000)
        v = tail_ge(k, n, p) if lower else 1 - tail_ge(k + 1, n, p)
        if (v < F(1, 40)) == lower:
            lo = mid
        else:
            hi = mid
    return (lo + 50) // 100


for name, want in seal["files"].items():
    p = os.path.join(root, name)
    got = "blake3:" + blake3.blake3(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "missing"
    print("sealed file", name, "unchanged" if got == want else "CHANGED " + got)

for path in sys.argv[3:]:
    r = json.load(open(path, encoding="utf-8"))
    n = r["swaps"]
    print(path, "block", r["block"], "stages", r["stages"], "swaps", n)
    for k, h in r["hits"].items():
        print("  %-9s %3d  rate %4d  low %4d  high %4d (tenths of a percent)" % (k, h, (2000 * h + n) // (2 * n), bound(h, n, True), bound(h, n, False)))
