"""Third pass: a fast canonical form, and a small generating set saved for the LexLean proofs.
Usage: census3.py <atlas-core.json> <explorer index.html> <instance_group.npy> <census.json> <out.json>
"""
import sys, json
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
sig, tau = np.array(C["sigma"]), np.array(C["tau"])
P = lambda *a: print(*a, flush=True)
res = {}


def canonical(Gm):
    """Canonical Gram matrix of a finite vector set, from its Gram matrix in any order.
    Build a spanning sequence of cells greedily: at each step take the least new row of inner
    products that raises the rank, keeping every sequence that achieves it. Then order all cells
    by their inner products with the sequence and take the least resulting matrix."""
    n = len(Gm)
    full = np.linalg.matrix_rank(Gm.astype(float))
    seqs = np.zeros((1, 0), dtype=np.int64)
    while seqs.shape[1] < full:
        k = seqs.shape[1]
        m = len(seqs)
        print('   level', k, 'sequences', m, flush=True)
        # rows[i, c] = inner products of candidate c with sequence i, then its own norm
        rows = np.concatenate([Gm[seqs] .transpose(0, 2, 1) if k else np.zeros((m, n, 0), dtype=np.int64),
                               np.broadcast_to(np.diag(Gm)[None, :, None], (m, n, 1))], axis=2)
        flat = rows.reshape(m * n, k + 1)
        uniq = np.unique(flat, axis=0)
        s0 = seqs[0]
        chosen = None
        for r in uniq:  # np.unique returns rows in lexicographic order
            # does a candidate with this row raise the rank? Decided on the Gram matrix alone.
            Gs = Gm[np.ix_(s0, s0)] if k else np.zeros((0, 0))
            T = np.zeros((k + 1, k + 1))
            T[:k, :k] = Gs
            T[k, :k] = r[:k]
            T[:k, k] = r[:k]
            T[k, k] = r[k]
            if np.linalg.matrix_rank(T) == k + 1:
                chosen = r
                break
        hit = (rows == chosen[None, None, :]).all(axis=2)
        if k:
            for j in range(k):  # a candidate already in the sequence cannot be chosen
                hit[np.arange(m), seqs[:, j]] = False
        ii, cc = np.nonzero(hit)
        seqs = np.concatenate([seqs[ii], cc[:, None]], axis=1)
    best = None
    for s in seqs:
        sigs = Gm[:, s]
        orderc = np.lexsort(sigs.T[::-1])
        if len({tuple(x) for x in sigs.tolist()}) != n:
            continue
        b = Gm[np.ix_(orderc, orderc)].tobytes()
        if best is None or b < best[0]:
            best = (b, orderc)
    M = Gm[np.ix_(best[1], best[1])]
    return M, len(seqs), best[1]


M0, ties, order0 = canonical(G)
addr = lambda M: "blake3:" + blake3.blake3(json.dumps(M.tolist(), separators=(",", ":")).encode()).hexdigest()
rng = np.random.default_rng(7)
same = True
for trial in range(3):
    perm = rng.permutation(N)
    W = (V[perm][:, rng.permutation(8)]) * rng.choice([-1, 1], 8)
    if trial >= 2:  # also move the whole set by one of its ambient symmetries: negate and reverse order
        W = -W[::-1]
    M1, _, _ = canonical(W @ W.T)
    same &= bool((M1 == M0).all())
res["canonical_form_address"] = addr(M0)
res["canonical_spanning_sequences_tied"] = int(ties)
res["canonical_form_unchanged_under_3_random_presentations"] = same
res["canonical_order_of_cells"] = [int(x) for x in order0]
np.save(out.replace(".json", "_canonical_gram.npy"), M0)
P("canonical form address:", res["canonical_form_address"])
P("spanning sequences tied at the end:", ties, "(the symmetry count is 9216)")
P("unchanged under 3 random reorderings and coordinate changes:", same)
P("first row of the canonical matrix, as value counts:", {int(v): int((M0[0] == v).sum()) for v in sorted(set(M0[0].tolist()))})


def closure_size(gens):
    seen = {ident.tobytes()}
    fr = [ident]
    while fr:
        nf = []
        for x in fr:
            for g in gens:
                y = g[x]
                if y.tobytes() not in seen:
                    seen.add(y.tobytes())
                    nf.append(y)
        fr = nf
    return len(seen)


def order(p):
    q, n = p, 1
    while not (q == ident).all():
        q, n = q[p], n + 1
    return n


gens = [sig, tau]
sizes = [closure_size(gens)]
invs = [p for p in Pm if order(p) == 2]
for target in (4608, 9216):
    for p in invs:
        c = closure_size(gens + [p])
        if c == target:
            gens.append(p)
            sizes.append(c)
            break
res["generators"] = [g.tolist() for g in gens]
res["generator_orders"] = [order(g) for g in gens]
res["subgroup_sizes"] = sizes
P("generators: the two rotations and two involutions; subgroup sizes", sizes)
# facts measured in the second pass, recorded here
res["second_pass"] = {"free_Z4xZ8_subgroups": 36, "all_equivalent_under_symmetry": True, "normaliser_order": 256,
                      "involutions_swapping_outer_levels": 36, "of_those_commuting_with_context_rotation": 0,
                      "of_those_commuting_with_scope_rotation": 4, "of_those_normalising_rotation_group": 36,
                      "group_structures_on_cells_sampled_types": 15, "abelian_group_structure_found": False}
json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
