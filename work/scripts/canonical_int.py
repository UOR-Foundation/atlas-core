"""Canonical form of the Atlas, integers only: every rank decision is made with exact fractions.
Usage: canonical_int.py <atlas-core.json> <out.json>"""
import sys, json
from fractions import Fraction
import numpy as np
import blake3

core, out = sys.argv[1:3]
cells = json.load(open(core))["object"]["cells"]
V = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=np.int64)
N = 96
G = V @ V.T
P = lambda *a: print(*a, flush=True)
res = {"arithmetic": "integers and exact fractions only"}


def exact_rank(rows):
    M = [[Fraction(int(x)) for x in r] for r in rows]
    r = 0
    for c in range(len(M[0]) if M else 0):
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


def canonical(Gm):
    """Canonical Gram matrix of a finite vector set, from its Gram matrix in any order.
    Build a spanning sequence of cells greedily: at each step take the least new row of inner
    products that raises the rank, keeping every sequence that achieves it. Then order all cells
    by their inner products with the sequence and take the least resulting matrix."""
    n = len(Gm)
    full = exact_rank(Gm.tolist())
    seqs = np.zeros((1, 0), dtype=np.int64)
    while seqs.shape[1] < full:
        k = seqs.shape[1]
        m = len(seqs)
        # rows[i, c] = inner products of candidate c with sequence i, then its own norm
        rows = np.concatenate([Gm[seqs] .transpose(0, 2, 1) if k else np.zeros((m, n, 0), dtype=np.int64),
                               np.broadcast_to(np.diag(Gm)[None, :, None], (m, n, 1))], axis=2)
        flat = rows.reshape(m * n, k + 1)
        uniq = np.unique(flat, axis=0)
        s0 = seqs[0]
        chosen = None
        for r in uniq:  # np.unique returns rows in lexicographic order
            # does a candidate with this row raise the rank? Decided on the Gram matrix alone.
            Gs = Gm[np.ix_(s0, s0)] if k else np.zeros((0, 0), dtype=np.int64)
            T = np.zeros((k + 1, k + 1), dtype=np.int64)
            T[:k, :k] = Gs
            T[k, :k] = r[:k]
            T[:k, k] = r[:k]
            T[k, k] = r[k]
            if exact_rank(T.tolist()) == k + 1:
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



M0, ties, order0 = canonical(G)
addr = "blake3:" + blake3.blake3(json.dumps(M0.tolist(), separators=(",", ":")).encode()).hexdigest()
rng = np.random.default_rng(11)
same = True
for trial in range(2):
    W = (V[rng.permutation(N)][:, rng.permutation(8)]) * rng.choice([-1, 1], 8)
    M1, _, _ = canonical(W @ W.T)
    same &= bool((M1 == M0).all())
res.update({"canonical_form_address": addr, "spanning_sequences_tied": int(ties), "unchanged_under_2_random_presentations": same,
            "canonical_order_of_cells": [int(x) for x in order0]})
P("canonical form address (integer-only):", addr)
P("tied sequences:", ties, "| unchanged under 2 random presentations:", same)
json.dump(res, open(out, "w"), indent=1)
