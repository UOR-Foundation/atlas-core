"""Integer-only re-computation of the facts that earlier scripts obtained with floating point.
No floats anywhere in this file: Python integers and exact fractions only.

- rank of the 96 vectors
- the space of 8 x 8 maps commuting with the four generators (exact rank of an integer system)
- the decoy: its census, tight frame, and the local counts that tell it from the Atlas
Usage: exact.py <atlas-core.json> <explorer index.html> <census4.json> <formal_q.json> <out.json>
"""
import sys, json
from fractions import Fraction

core, html, c4, fq, out = sys.argv[1:6]
cells = json.load(open(core))["object"]["cells"]
V = [list(map(int, c["coordinate"]["root_doubled"])) for c in cells]
N = 96
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
P = lambda *a: print(*a, flush=True)
res = {"arithmetic": "integers and exact fractions only"}


def rank(rows):
    M = [[Fraction(x) for x in r] for r in rows]
    r = 0
    ncol = len(M[0])
    for c in range(ncol):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for i in range(r + 1, len(M)):
            if M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


res["rank_of_the_vectors"] = rank(V)
P("rank of the 96 vectors (exact):", res["rank_of_the_vectors"])

# generators as exact matrices: entries are quarter-integers, stored times 4
mats = {k: [[int(x) for x in row] for row in m] for k, m in json.load(open(c4))["generator_matrices_times_4"].items()}
for k, M in mats.items():  # exact check that each matrix maps the cell set to itself
    imgs = {tuple(sum(M[i][j] * v[j] for j in range(8)) for i in range(8)) for v in V}
    assert imgs == {tuple(4 * x for x in v) for v in V}, k
# X M = M X, in the 64 unknown entries of X; integer coefficients (times 4)
rows = []
for M in mats.values():
    for i in range(8):
        for j in range(8):
            r = [0] * 64
            for k in range(8):
                r[i * 8 + k] += M[k][j]   # (X M)[i][j] = sum_k X[i][k] M[k][j]
                r[k * 8 + j] -= M[i][k]   # (M X)[i][j] = sum_k M[i][k] X[k][j]
            rows.append(r)
rk = rank(rows)
res["commuting_maps_in_8_dimensions"] = 64 - rk
P("maps of 8-space commuting with all four generators: dimension", 64 - rk, "(exact)")

# the decoy
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
reps = [list(map(int, r)) for r in D["reps"]]
dec_classes = json.load(open(fq))["decoys"][0]["classes"]
W = [reps[c] for c in dec_classes] + [[-x for x in reps[c]] for c in dec_classes]
assert len({tuple(w) for w in W}) == 96


def census(X):
    out = set()
    for a in X:
        cnt = {}
        for b in X:
            g = dot(a, b)
            cnt[g] = cnt.get(g, 0) + 1
        out.add(tuple(sorted(cnt.items())))
    return out


def frame(X):
    return [[sum(x[i] * x[j] for x in X) for j in range(8)] for i in range(8)]


def local(X):
    """For each cell: ordered pairs (b, c) with all three inner products equal to +1 (4 when doubled)."""
    res_ = []
    for a in X:
        nb = [b for b in X if dot(a, b) == 4]
        res_.append(sum(1 for b in nb for c in nb if dot(b, c) == 4))
    return res_


res["atlas_census"] = [list(map(list, t)) for t in census(V)]
res["decoy_census"] = [list(map(list, t)) for t in census(W)]
fa, fd = frame(V), frame(W)
tight = lambda Fm: all(Fm[i][j] == (Fm[0][0] if i == j else 0) for i in range(8) for j in range(8))
la, ld = local(V), local(W)
res["atlas_is_tight_frame"], res["decoy_is_tight_frame"] = tight(fa), tight(fd)
res["atlas_local_counts"] = sorted(set(la))
res["decoy_local_counts"] = sorted(set(ld))
res["decoy_vectors"] = W
res["decoy_witness_cells"] = [ld.index(min(ld)), ld.index(max(ld))]
P("census, Atlas:", sorted(census(V))[0], "| decoy has the same census:", census(V) == census(W))
P("tight frame, Atlas:", tight(fa), "| decoy:", tight(fd))
P("local counts (ordered pairs of mutual +1 neighbours), Atlas:", sorted(set(la)), "| decoy:", sorted(set(ld)))
P("decoy lies in the same 240 vectors and shares", len({tuple(v) for v in V} & {tuple(w) for w in W}), "of its 96 vectors with the Atlas")
json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
