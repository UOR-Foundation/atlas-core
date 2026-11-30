"""Pool the scale test's rows per direction (whole-number counts), print them with exact 95 percent intervals,
and write a LexLean module in which Lean's kernel applies the sealed rules (CodeRules.lex.tex).
Usage: scale_results.py <folder with *--to--*.jsonl> <gen_code_results.py> <out ScaleResults.lex.tex>"""
import glob, json, os, subprocess, sys
from fractions import Fraction as F
from math import comb

folder, gen, out = sys.argv[1:4]
NAMES = ["self", "scramble", "own", "atlas", "decoy", "turned", "random", "fitted"]


def bound(k, n, lower):
    if (lower and k == 0) or (not lower and k == n):
        return 0 if lower else 1000
    lo, hi = 0, 100000
    tail = lambda kk, p: sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(kk, n + 1))
    while hi - lo > 1:
        mid = (lo + hi) // 2
        p = F(mid, 100000)
        v = tail(k, p) if lower else 1 - tail(k + 1, p)
        if (v < F(1, 40)) == lower:
            lo = mid
        else:
            hi = mid
    return (lo + 50) // 100


pooled = []
for path in sorted(glob.glob(os.path.join(folder, "*--to--*.jsonl"))):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    if not rows:
        continue
    name = os.path.basename(path)[:-6].replace("--to--", " to ")
    hits = {k: sum(r["hits"][k] for r in rows) for k in NAMES}
    n = sum(r["swaps"] for r in rows)
    left = {k: sum(r["left_over_per_1000"][k] * r["swaps"] for r in rows) // max(n, 1) for k in rows[0]["left_over_per_1000"]}
    p = path[:-6] + ".pooled.json"
    json.dump({"model": name, "swaps": n, "hits": hits, "seeds": len(rows), "left_over_per_1000": left}, open(p, "w"), indent=1)
    pooled.append(p)
    print("%s: %d swaps over %d seeds" % (name, n, len(rows)))
    for k in NAMES:
        print("   %-9s %3d  %5.1f%%  (%.1f to %.1f)" % (k, hits[k], 100 * hits[k] / n, bound(hits[k], n, True) / 10, bound(hits[k], n, False) / 10))
    print("   left over per 1000:", left)
tmp = out + ".tmp"
print(subprocess.run([sys.executable, gen, tmp] + pooled, capture_output=True, text=True).stdout)
s = open(tmp, encoding="utf-8").read().replace("{CodeResults}", "{ScaleResults}")
open(out, "w", encoding="utf-8", newline="\n").write(s)
os.remove(tmp)
print("wrote", out)
