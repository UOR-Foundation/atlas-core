"""Formal questions Q1 and Q2 of the applied round, computed (to be proved in LexLean after).

Q1. Is there a set of 96 vectors among the 240 the Atlas generates, in opposite pairs, where every
    cell sees 1, 20, 54, 20, 1, that is not the Atlas?
Q2. Which linear maps of 8-dimensional space commute with the four generators? And are the 11 kinds
    of pairs separated by the inner product together with the six block systems?
Doubled coordinates. Usage: formal_q.py <atlas-core.json> <explorer index.html> <census.json> <census_facts.json> <census4.json> <out.json>
"""
import sys, json, collections, itertools, time
import numpy as np

core, html, cj, fj, c4, out = sys.argv[1:7]
cells = json.load(open(core))["object"]["cells"]
C, F, C4 = json.load(open(cj)), json.load(open(fj)), json.load(open(c4))
V = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=np.int64)
N = 96
G = V @ V.T
P = lambda *a: print(*a, flush=True)
res = {}
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
reps = np.array(D["reps"], dtype=np.int64)  # 120 classes
Gc = reps @ reps.T
adj = (Gc != 0) & ~np.eye(120, dtype=bool)  # classes not perpendicular
cls_of = {}
for i, r in enumerate(reps.tolist()):
    cls_of[tuple(r)] = i
    cls_of[tuple(-x for x in r)] = i
atlas = sorted({cls_of[tuple(v)] for v in V.tolist()})


def local_signature(S):
    """Invariant of a 48-class set: for each class, the number of edges among its 20 inside neighbours."""
    S = list(S)
    sub = adj[np.ix_(S, S)]
    tri = (sub.astype(int) @ sub.astype(int) * sub).sum(1) // 2
    return tuple(sorted(tri.tolist()))


def is_frame(S):
    X = reps[list(S)]
    M = 2 * X.T @ X
    return bool((M == M[0, 0] * np.eye(8, dtype=np.int64)).all())


sigA = local_signature(atlas)
P("Atlas: triangles through each class (sorted, distinct values):", sorted(set(sigA)), "| tight frame:", is_frame(atlas))

# ---- Q1: annealing search for 48 classes, each with exactly 20 neighbours inside
rng = np.random.default_rng(0)
A = adj.astype(np.int64)
found = {}
t0 = time.time()
restarts = 0
while time.time() - t0 < 240:
    restarts += 1
    inS = np.zeros(120, dtype=bool)
    inS[rng.choice(120, 48, replace=False)] = True
    deg = A @ inS
    cost = int(((deg[inS] - 20) ** 2).sum())
    T = 3.0
    for step in range(60000):
        if cost == 0:
            break
        i = rng.choice(np.nonzero(inS)[0])
        j = rng.choice(np.nonzero(~inS)[0])
        inS[i], inS[j] = False, True
        nd = deg - A[i] + A[j]
        nc = int(((nd[inS] - 20) ** 2).sum())
        if nc <= cost or rng.random() < np.exp((cost - nc) / T):
            deg, cost = nd, nc
        else:
            inS[i], inS[j] = True, False
        T = max(0.05, T * 0.9999)
    if cost == 0:
        S = tuple(np.nonzero(inS)[0].tolist())
        found.setdefault((local_signature(S), is_frame(S)), S)
P("annealing restarts:", restarts, "| distinct solution types found:", len(found))
decoys = []
for (sig, fr), S in found.items():
    same = sig == sigA
    out_deg = sorted(set((A @ np.isin(np.arange(120), S))[~np.isin(np.arange(120), S)].tolist()))
    P("  type: triangle values", sorted(set(sig)), "| tight frame:", fr, "| neighbours inside, seen from outside:", out_deg, "| same signature as the Atlas:", same)
    if not same:
        decoys.append({"classes": list(map(int, S)), "tight_frame": fr, "triangle_values": sorted(set(sig))})
res["atlas_triangle_signature_values"] = sorted(set(sigA))
res["decoys_found"] = len(decoys)
res["decoys"] = decoys
P("decoys (same census, different local structure):", len(decoys), "| of which tight frames:", sum(d["tight_frame"] for d in decoys))

# ---- Q2a: maps of 8-space commuting with the four generators
mats = [np.array(m, dtype=float) / 4 for m in C4["generator_matrices_times_4"].values()]
rows = []
for M in mats:
    # X M - M X = 0 as a linear system in the 64 entries of X
    rows.append(np.kron(np.eye(8), M.T) - np.kron(M, np.eye(8)))
K = np.vstack(rows)
sv = np.linalg.svd(K, compute_uv=False)
dim = int((sv < 1e-9).sum())
res["commuting_maps_in_8_dimensions"] = dim
P("linear maps of 8-space commuting with all four generators: a space of dimension", dim, "(1 means only multiples of the identity)")

# ---- Q2b: are the 11 kinds of pairs separated by inner product + block systems?
gens = [np.array(g) for g in F["generators"].values()]
par = list(range(N * N))


def find(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


for g in gens:
    for a in range(N):
        for b in range(N):
            ra, rb = find(a * N + b), find(int(g[a]) * N + int(g[b]))
            if ra != rb:
                par[ra] = rb
kind_raw = np.array([find(x) for x in range(N * N)]).reshape(N, N)
systems = [(b["block_size"], b["labels"]) for b in C["block_systems"]]
code = {}
for a in range(N):
    for b in range(N):
        c = (int(G[a, b]),) + tuple(int(lab[a] == lab[b]) for _, lab in sorted(systems))
        code.setdefault(c, set()).add(int(kind_raw[a, b]))
res["kinds"] = len(set(kind_raw.flatten().tolist()))
res["codes"] = len(code)
res["kinds_separated_by_inner_product_and_blocks"] = all(len(v) == 1 for v in code.values()) and len(code) == res["kinds"]
P("kinds of pairs:", res["kinds"], "| distinct (inner product, same-block pattern) codes:", len(code), "| the codes separate the kinds exactly:", res["kinds_separated_by_inner_product_and_blocks"])
sizes = sorted(s for s, _ in systems)
for c, v in sorted(code.items()):
    n = sum(1 for b in range(N) if ((int(G[0, b]),) + tuple(int(lab[0] == lab[b]) for _, lab in sorted(systems))) == c)
    P("   inner product %3d | same block of %s : %s | cells of this kind seen from one cell: %d" % (c[0], sizes, list(c[1:]), n))
json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
