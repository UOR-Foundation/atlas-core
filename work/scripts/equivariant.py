"""Search for a bridge under which the Atlas transforms act as E8 symmetries.

Setting. Classes are (h < 4, d < 3, l < 8). sigma rotates h, tau rotates l, mu sends d to 2 - d.
The identification with label vertices is the proved one (Classes.lex.tex): within a level the
graph edges join a class to its sigma-neighbours and to its tau^2-neighbours, and levels 0-1 and
1-2 are joined class by class.

Wanted: a bijection phi from the 96 classes onto the 96 roots of the instance A0, and isometries
S, T of the instance (S of order 4, T of order 8, commuting, acting freely) with
  phi(sigma c) = S phi(c),  phi(tau c) = T phi(c),
every graph edge sent to inner product -1, and mu preserving all inner products.
Doubled coordinates throughout: inner product -1 reads -4.

Usage: equivariant.py <explorer index.html> <out.json>
"""
import sys, json, itertools, time
import numpy as np

html, out = sys.argv[1], sys.argv[2]
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
reps = [tuple(D["reps"][c]) for b in D["blocks"] for c in b]
X = np.array(reps + [tuple(-x for x in r) for r in reps], dtype=np.int64)  # the 96 roots
idx = {tuple(r): i for i, r in enumerate(X.tolist())}
G = X @ X.T
t0 = time.time()

# ---- 1. the symmetry group of the root set: isometries mapping the 96 roots to themselves
basis = []
for i in range(96):  # greedy basis of 8 independent roots
    if np.linalg.matrix_rank(X[basis + [i]]) == len(basis) + 1:
        basis.append(i)
    if len(basis) == 8:
        break
B = X[basis]
det = round(np.linalg.det(B))
Binv_det = np.rint(np.linalg.inv(B) * det).astype(np.int64)
assert (B @ Binv_det == det * np.eye(8, dtype=np.int64)).all()
A = X @ Binv_det  # root = (A / det) @ B
perms = []


def extend(images):
    k = len(images)
    if k == 8:
        Y = A @ X[images]
        if (Y % det).any():
            return
        Y //= det
        p = [idx.get(tuple(r)) for r in Y.tolist()]
        if None not in p and len(set(p)) == 96:
            perms.append(p)
        return
    need = G[basis[k], basis[:k]]
    for c in range(96):
        if G[c, c] == 8 and (G[c, images] == need).all() and c not in images:
            extend(images + [c])


extend([])
P = np.array(perms)
print("symmetry group of the instance's 96 roots: order", len(P), "(%.0fs)" % (time.time() - t0), flush=True)
key = {tuple(p): i for i, p in enumerate(P.tolist())}
ident = np.arange(96)


def order(p):
    q, n = p, 1
    while not (q == ident).all():
        q, n = q[p], n + 1  # q = q composed with p
    return n


orders = np.array([order(p) for p in P])
print("element orders:", dict(sorted({int(o): int((orders == o).sum()) for o in set(orders)}.items())), flush=True)
neg = np.array([idx[tuple(-x for x in r)] for r in X.tolist()])

# ---- 2. commuting pairs S (order 4), T (order 8) generating a free action of Z4 x Z8
found = []
T8 = [p for p, o in zip(P, orders) if o == 8]
S4 = [p for p, o in zip(P, orders) if o == 4]
levelpairs = [(0, 1), (1, 2)]
for T in T8:
    T2, T4 = T[T], T[T][T[T]]
    for S in S4:
        if not (S[T] == T[S]).all():
            continue
        # free action: no element S^a T^b other than the identity fixes a root
        elems, q = {}, ident
        free = True
        Sp = ident
        for a in range(4):
            Tp = Sp
            for b in range(8):
                if (a, b) != (0, 0) and (Tp == ident).any():
                    free = False
                elems[(a, b)] = Tp
                Tp = T[Tp]
            Sp = S[Sp]
        if not free or len({tuple(e) for e in elems.values()}) != 32:
            continue
        # within-level edges: class ~ sigma class, class ~ tau^2 class, on every root
        if not ((G[ident, S] == -4).all() and (G[ident, T2] == -4).all()):
            continue
        orbit = lambda r: sorted({int(e[r]) for e in elems.values()})
        orbs, seen = [], set()
        for r in range(96):
            if r not in seen:
                o = orbit(r)
                orbs.append(o)
                seen |= set(o)
        if len(orbs) != 3:
            continue
        for mid in range(3):
            lo, hi = [o for k, o in enumerate(orbs) if k != mid]
            r1 = orbs[mid][0]
            for r0 in lo:
                if G[r1, r0] != -4:
                    continue
                for r2 in hi:
                    if G[r1, r2] != -4:
                        continue
                    phi = {}
                    for (a, b), e in elems.items():
                        for d, r in ((0, r0), (1, r1), (2, r2)):
                            phi[(a, d, b)] = int(e[r])
                    cls = sorted(phi)
                    img = np.array([phi[c] for c in cls])
                    mu_img = np.array([phi[(a, 2 - d, b)] for (a, d, b) in cls])
                    if (G[np.ix_(img, img)] == G[np.ix_(mu_img, mu_img)]).all():
                        which = [name for name, e in (("sigma^2", S[S]), ("tau^4", T4), ("sigma^2 tau^4", S[S][T4])) if (e == neg).all()]
                        found.append((S, T, phi, which))
                        break
                if found and found[-1][0] is S and found[-1][1] is T:
                    break
            if found and found[-1][0] is S and found[-1][1] is T:
                break
    if len(found) >= 200:
        break
print("commuting free pairs with all conditions met:", len(found), "(%.0fs)" % (time.time() - t0), flush=True)
if not found:
    print("none: under this identification no bridge makes sigma, tau and mu act as E8 symmetries")
    sys.exit(0)
from collections import Counter
print("negation equals:", Counter(", ".join(w) or "no group element" for _, _, _, w in found))
pick = next((f for f in found if f[3]), found[0])
S, T, phi, which = pick
M = lambda p: (np.rint(np.linalg.solve(B.astype(float), X[p[basis]].astype(float))).astype(int)).T.tolist()
rec = {"phi": {"%d,%d,%d" % k: X[v].tolist() for k, v in sorted(phi.items())},
       "S": M(S), "T": M(T), "negation_is": which, "group_order": int(len(P))}
json.dump(rec, open(out, "w"))
print("wrote", out, "| negation is", which or "not in the group")
