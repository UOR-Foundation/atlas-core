"""Search for a map from the 96-vertex Atlas (atlas-embeddings) into the E8 roots.

Required (the repo's Definition 3.1.1): injective, and adjacent vertices go to roots with
inner product -1. Options add further conditions:
  --mirror   the mirror (flip e7) goes to the negative root, so the image is 48 sign pairs
  --strict   non-adjacent vertices never have inner product -1 (an induced embedding)
Bitmask constraint search with smallest-domain-first choice. Doubled coordinates.
Usage: bridge_solve.py <out.json> [--mirror] [--strict] [--limit N]
"""
import sys, json, time

out = sys.argv[1]
mirror, strict = "--mirror" in sys.argv, "--strict" in sys.argv
limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 5_000_000

labels = [(e1, e2, e3, d, e6, e7) for e1 in (0, 1) for e2 in (0, 1) for e3 in (0, 1)
          for e6 in (0, 1) for e7 in (0, 1) for d in (-1, 0, 1)]
index = {l: i for i, l in enumerate(labels)}


def neighbours(l):
    e1, e2, e3, d, e6, e7 = l
    f4 = 0 if d in (-1, 1) else 1
    f5 = 0 if d in (-1, 1) else -1
    return {(1 - e1, e2, e3, d, e6, e7), (e1, 1 - e2, e3, d, e6, e7), (e1, e2, 1 - e3, d, e6, e7),
            (e1, e2, e3, d, 1 - e6, e7), (e1, e2, e3, f4, e6, e7), (e1, e2, e3, f5, e6, e7)} - {l}


adj = [{index[n] for n in neighbours(l)} for l in labels]
tau = [index[(l[0], l[1], l[2], l[3], l[4], 1 - l[5])] for l in labels]

roots = []
for i in range(8):
    for j in range(i + 1, 8):
        for si in (1, -1):
            for sj in (1, -1):
                v = [0] * 8
                v[i], v[j] = 2 * si, 2 * sj
                roots.append(tuple(v))
for pat in range(256):
    v = tuple(-1 if (pat >> i) & 1 else 1 for i in range(8))
    if sum(x < 0 for x in v) % 2 == 0:
        roots.append(v)
rid = {r: i for i, r in enumerate(roots)}
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
NEG = [rid[tuple(-x for x in r)] for r in roots]
M1 = [sum(1 << j for j in range(240) if dot(roots[i], roots[j]) == -4) for i in range(240)]
FULL = (1 << 240) - 1

if "--instance" in sys.argv:  # restrict the target to the 96 roots of the explorer's instance A0
    html = sys.argv[sys.argv.index("--instance") + 1]
    line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
    D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
    inst = [tuple(D["reps"][c]) for blk in D["blocks"] for c in blk]
    FULL0 = sum((1 << rid[r]) | (1 << NEG[rid[r]]) for r in inst)
else:
    FULL0 = FULL
if "--table" in sys.argv:  # test the repo's hard-coded table instead of searching
    import re
    src = open(sys.argv[sys.argv.index("--table") + 1], encoding="utf-8").read()
    body = src[src.index("const CERTIFIED_EMBEDDING"):]
    rows = [l for l in body[body.index("= [") + 3: body.index("];")].splitlines() if not l.strip().startswith("//")]
    table = [int(x) for x in re.findall(r"\d+", " ".join(rows))]
    assert len(table) == 96
    E = [(i, j) for i in range(96) for j in adj[i] if i < j]
    good = sum(dot(roots[table[i]], roots[table[j]]) == -4 for i, j in E)
    print("repo table: injective %s; edges sent to inner product -1: %d of %d; mirror sent to the negative root: %d of 96; sign pairs in image: %d"
          % (len(set(table)) == 96, good, len(E), sum(table[tau[i]] == NEG[table[i]] for i in range(96)),
             sum(NEG[r] in set(table) for r in table) // 2))
    sys.exit(0)
verts = [i for i, l in enumerate(labels) if l[5] == 0] if mirror else list(range(96))
vset = set(verts)
nadj = {v: adj[v] & vset for v in verts}
steps = 0
t0 = time.time()


def solve(dom, assign):
    global steps
    if len(assign) == len(verts):
        return assign
    steps += 1
    if steps > limit:
        return None
    v = min((w for w in verts if w not in assign), key=lambda w: bin(dom[w]).count("1"))
    d = dom[v]
    while d:
        low = d & -d
        r = low.bit_length() - 1
        d ^= low
        nd = dict(dom)
        ok = True
        forbid = ~((1 << r) | ((1 << NEG[r]) if mirror else 0)) & FULL
        for w in verts:
            if w in assign or w == v:
                continue
            m = nd[w] & forbid
            if w in nadj[v]:
                m &= M1[r]
            elif strict:
                m &= ~M1[r] & FULL
            if not m:
                ok = False
                break
            nd[w] = m
        if ok:
            assign[v] = r
            res = solve(nd, assign)
            if res is not None:
                return res
            del assign[v]
        if steps > limit:
            return None
    return None


sys.setrecursionlimit(10000)
dom0 = {v: FULL0 for v in verts}
dom0[verts[0]] = FULL0 & -FULL0  # fix one root (any root can be moved to any other by a symmetry)
res = solve(dom0, {})
print("mirror=%s strict=%s: found=%s, %d steps, %.1fs" % (mirror, strict, res is not None, steps, time.time() - t0), flush=True)
if res is None:
    print("exhausted" if steps <= limit else "step limit reached: no conclusion", flush=True)
    sys.exit(0)
phi = [None] * 96
for v, r in res.items():
    phi[v] = r
    if mirror:
        phi[tau[v]] = NEG[r]
assert len(set(phi)) == 96
edges = [(i, j) for i in range(96) for j in adj[i] if i < j]
assert all(dot(roots[phi[i]], roots[phi[j]]) == -4 for i, j in edges)
extra = sum(dot(roots[phi[i]], roots[phi[j]]) == -4 for i in range(96) for j in range(i) if j not in adj[i])
pairs = sum(NEG[r] in set(phi) for r in phi) // 2
print("verified: injective; all %d edges have inner product -1; sign pairs in image %d; non-edges with inner product -1: %d"
      % (len(edges), pairs, extra), flush=True)
json.dump({"phi": [list(roots[r]) for r in phi], "mirror": mirror, "strict": strict}, open(out, "w"))
