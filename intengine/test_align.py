"""Checks of the exact alignment on made-up data. Integers only.
1. Planted Atlas: data built from Atlas cells turned by a hidden exact rotation, plus noise.
   The search must (a) return exactly orthogonal matrices, (b) leave less over than the unturned Atlas,
   (c) leave less over for the Atlas than for the decoy given the same search. This shows the test can see an Atlas if one is there.
2. No structure: data with no preferred directions. Reported, to show what the search gives each code by fitting alone.
Usage: test_align.py <atlas-core.json> <exact.json>
"""
import json, random, sys
import numpy as np
import align as A

I64 = np.int64
cells = json.load(open(sys.argv[1], encoding="utf-8"))["object"]["cells"]
atlas = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=I64)
decoy = np.array(json.load(open(sys.argv[2], encoding="utf-8"))["decoy_vectors"], dtype=I64)
rng = random.Random(7)
C, FIT, HELD = 3, 60, 60


def hidden():
    N, D = np.eye(8, dtype=I64), 1
    for _ in range(4):
        mv = A.MOVES[rng.randrange(len(A.MOVES))]
        N, D = A.apply_move(N.T.copy(), mv).T, D * mv[5]
    return N, D


def planted(count):
    out = np.zeros((count, C, 8), dtype=I64)
    for c in range(C):
        N, D = rots[c]
        for n in range(count):
            v = (atlas[rng.randrange(96)] @ N.T) * rng.randrange(2000, 6000) // D
            out[n, c] = v + np.array([rng.randrange(-600, 601) for _ in range(8)], dtype=I64)
    return out


def plain(count):
    return np.array([[[sum(rng.randrange(-1000, 1001) for _ in range(6)) for _ in range(8)] for _ in range(C)] for _ in range(count)], dtype=I64)


def report(name, fit, held):
    zero = np.zeros(C * 8, dtype=I64)
    states = [h.reshape(-1) for h in held]
    whole = sum(int(v) * int(v) for h in states for v in h)
    got = {}
    for label, book, turn in (("atlas, turned by the search", atlas, True), ("decoy, turned by the search", decoy, True), ("atlas, as stored", atlas, False)):
        Bs, Ds = A.fit_book(fit, book)[:2] if turn else A.identity_book(book, C)
        got[label] = A.left_over(states, zero, Bs, Ds, 8, 1)
        print("  %-28s left over %4d per 1000" % (label, 1000 * got[label] // whole))
    return got


rots = [hidden() for _ in range(C)]
print("planted Atlas, held-out data:")
g = report("planted", planted(FIT), planted(HELD))
assert g["atlas, turned by the search"] < g["atlas, as stored"], "search did not improve on the stored position"
assert g["atlas, turned by the search"] < g["decoy, turned by the search"], "search could not tell a planted Atlas from the decoy"
print("no structure, held-out data:")
report("plain", plain(FIT), plain(HELD))
print("ok")
