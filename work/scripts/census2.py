"""Second pass of the census: uniqueness of the rotation group, the reflection candidates,
group structures on the cells, a small generating set, and a canonical form.
Usage: census2.py <atlas-core.json> <explorer index.html> <instance_group.npy> <census.json> <out.json>
"""
import sys, json, collections, itertools
import numpy as np
import blake3

core, html, cache, cj, out = sys.argv[1:6]
cells = json.load(open(core))["object"]["cells"]
C = json.load(open(cj))
V = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=np.int64)
N = 96
G = V @ V.T
key = {tuple(v): i for i, v in enumerate(V.tolist())}
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
reps = [tuple(D["reps"][c]) for b in D["blocks"] for c in b]
Xl = reps + [tuple(-x for x in r) for r in reps]
to_cell = np.array([key[x] for x in Xl])
Pm = to_cell[np.load(cache)[:, np.argsort(to_cell)]]
ident = np.arange(N)
idx = {p.tobytes(): i for i, p in enumerate(Pm)}
invp = np.argsort
sig, tau, neg = (np.array(C[k]) for k in ("sigma", "tau", "negation"))
levels = np.array([c["coordinate"]["modality"] for c in cells])
P = lambda *a: print(*a, flush=True)
res = {}


def closure(gens):
    seen = {ident.tobytes(): ident}
    fr = [ident]
    while fr:
        nf = []
        for x in fr:
            for g in gens:
                y = g[x]
                if y.tobytes() not in seen:
                    seen[y.tobytes()] = y
                    nf.append(y)
        fr = nf
    return seen


def order(p):
    q, n = p, 1
    while not (q == ident).all():
        q, n = q[p], n + 1
    return n


orders = np.array([order(p) for p in Pm])

# ---- a. the rotation group: how many such subgroups, and are they all equivalent?
H0 = closure([sig, tau])
H0set = frozenset(H0)
subgroups = set()
S4, T8 = Pm[orders == 4], Pm[orders == 8]
for T in T8:
    for Sx in S4[(S4[:, T] == T[S4]).all(axis=1)]:
        H = closure([Sx, T])
        if len(H) == 32 and all((e == ident).all() or not (e == ident).any() for e in H.values()):
            subgroups.add(frozenset(H))
conj = {frozenset((g[np.frombuffer(e, dtype=sig.dtype)[invp(g)]]).tobytes() for e in H0set) for g in Pm}
normaliser = sum(1 for g in Pm if frozenset((g[np.frombuffer(e, dtype=sig.dtype)[invp(g)]]).tobytes() for e in H0set) == H0set)
res["rotation_subgroups"] = len(subgroups)
res["rotation_subgroups_equivalent_to_ours"] = len(conj & subgroups)
res["normaliser_of_rotation_group"] = normaliser
P("free Z4 x Z8 subgroups:", len(subgroups), "| equivalent to the model's under symmetry:", len(conj & subgroups), "| normaliser order:", normaliser)

# ---- b. reflection candidates: involutions that swap the two outer levels
cand = [p for p, o in zip(Pm, orders) if o == 2 and all(levels[p] == 2 - levels)]
rows = []
for p in cand:
    cs = bool((p[sig] == sig[p]).all())
    ct = bool((p[tau] == tau[p]).all())
    inv_s = bool((p[sig][p] == invp(sig)).all())
    inv_t = bool((p[tau][p] == invp(tau)).all())
    norm = frozenset((p[np.frombuffer(e, dtype=sig.dtype)[p]]).tobytes() for e in H0set) == H0set
    rows.append((int((p == ident).sum()), cs, ct, inv_s, inv_t, norm))
tab = collections.Counter(rows)
res["reflection_candidates"] = len(cand)
res["reflection_candidates_table"] = [{"count": n, "fixed_cells": k[0], "commutes_with_scope_rotation": k[1], "commutes_with_context_rotation": k[2],
                                       "inverts_scope_rotation": k[3], "inverts_context_rotation": k[4], "normalises_rotation_group": k[5]} for k, n in sorted(tab.items())]
P("involutions swapping the outer levels:", len(cand))
for r in res["reflection_candidates_table"]:
    P("  ", r)

# ---- c. a small generating set that contains the two rotations
gens = [sig, tau]
cur = len(closure(gens))
steps = [cur]
order_pref = sorted(range(len(Pm)), key=lambda i: (orders[i], i))
while cur < len(Pm):
    best = None
    for i in order_pref:
        c = len(closure(gens + [Pm[i]]))
        if c > cur and (best is None or c > best[0]):
            best = (c, i)
            if c == len(Pm):
                break
    gens.append(Pm[best[1]])
    cur = best[0]
    steps.append(cur)
res["generating_set_with_rotations"] = [g.tolist() for g in gens]
res["generating_set_orders"] = [int(order(g)) for g in gens]
res["generating_set_growth"] = steps
P("generating set: the two rotations plus", len(gens) - 2, "more; element orders", res["generating_set_orders"], "| subgroup sizes", steps)

# ---- d. group structures on the cells (regular subgroups): sample and classify
rng = np.random.default_rng(1)
types = collections.Counter()
for _ in range(20000):
    a, b = Pm[rng.integers(len(Pm))], Pm[rng.integers(len(Pm))]
    Hs = closure([a, b])
    if len(Hs) == 96 and len({int(e[0]) for e in Hs.values()}) == 96:
        el = list(Hs.values())
        ab = all((x[y] == y[x]).all() for x in el[:12] for y in el)
        sig_o = tuple(sorted(collections.Counter(order(e) for e in el).items()))
        types[(ab, sig_o)] += 1
res["regular_subgroup_types_sampled"] = [{"abelian": k[0], "element_orders": dict(k[1]), "times_found": v} for k, v in types.most_common()]
P("group structures on the 96 cells found by sampling:", len(types), "types;", "abelian among them:", any(k[0] for k in types))
for r in res["regular_subgroup_types_sampled"][:6]:
    P("  ", r)


# ---- e. canonical form: independent of the order of cells and of any rotation of the vectors
def canonical(Gm):
    """Canonical Gram matrix of a finite set of vectors given by its Gram matrix (any order).
    Greedy lexicographic choice of a spanning sequence of cells, keeping all ties; then order every
    cell by its inner products with that sequence; take the least resulting matrix."""
    n = len(Gm)
    rank_full = np.linalg.matrix_rank(Gm.astype(float))
    seqs = [[]]
    while True:
        cands = {}
        for s in seqs:
            r0 = np.linalg.matrix_rank(Gm[np.ix_(s, s)].astype(float)) if s else 0
            for c in range(n):
                if c in s:
                    continue
                t = s + [c]
                if np.linalg.matrix_rank(Gm[np.ix_(t, t)].astype(float)) == r0 + 1:
                    row = tuple(Gm[c, t].tolist())
                    cands.setdefault(row, []).append(t)
        if not cands:
            break
        best = min(cands)
        seqs = cands[best]
        if len(seqs[0]) == rank_full:
            break
    best = None
    for s in seqs:
        sigs = [tuple(Gm[c, s].tolist()) for c in range(n)]
        if len(set(sigs)) != n:
            continue
        orderc = sorted(range(n), key=lambda c: sigs[c])
        M = Gm[np.ix_(orderc, orderc)]
        b = M.tobytes()
        if best is None or b < best[0]:
            best = (b, M)
    return best[1], len(seqs)


M0, ties = canonical(G)
addr0 = "blake3:" + blake3.blake3(json.dumps(M0.tolist(), separators=(",", ":")).encode()).hexdigest()
same = True
for trial in range(6):
    perm = rng.permutation(N)
    cp = rng.permutation(8)
    sg = rng.choice([-1, 1], 8)
    W = (V[perm][:, cp]) * sg  # reorder the cells, permute and flip the coordinates
    M1, _ = canonical(W @ W.T)
    same &= (M1 == M0).all()
res["canonical_form_address"] = addr0
res["canonical_form_ties"] = ties
res["canonical_form_stable_under_6_random_represenations"] = bool(same)
res["canonical_first_row"] = M0[0].tolist()
np.save(out.replace(".json", "_canonical_gram.npy"), M0)
P("canonical form address:", addr0, "| spanning sequences tied at the end:", ties, "| unchanged under 6 random reorderings and coordinate changes:", same)
json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
