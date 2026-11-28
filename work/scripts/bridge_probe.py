"""Probe the claimed map from the 96-vertex Atlas (atlas-embeddings) to E8.

Roots are in doubled coordinates, so inner product -1 reads as -4 and norm 2 as 8.
Usage: bridge_probe.py <atlas-embeddings/src/embedding/mod.rs> <atlas-explorer/index.html>
"""
import sys, re, json, itertools

emb_src, html = sys.argv[1], sys.argv[2]

# ---- the 96-vertex Atlas, exactly as src/atlas/mod.rs builds it -------------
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
assert all(i in adj[j] for i in range(96) for j in adj[i])
edges = sum(len(a) for a in adj) // 2
tau = [index[(l[0], l[1], l[2], l[3], l[4], 1 - l[5])] for l in labels]
print("vertices", len(labels), "edges", edges, "degrees", sorted({len(a) for a in adj}))

# ---- E8 roots in the order of src/e8/mod.rs ---------------------------------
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
assert len(set(roots)) == 240
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
neg = lambda v: tuple(-x for x in v)

# ---- test the repo's hard-coded table ---------------------------------------
src = open(emb_src, encoding="utf-8").read()
body = src[src.index("const CERTIFIED_EMBEDDING"):]
rows = [l for l in body[body.index("= [") + 3: body.index("];")].splitlines() if not l.strip().startswith("//")]
table = [int(x) for x in re.findall(r"\d+", " ".join(rows))]
assert len(table) == 96
img = [roots[t] for t in table]
bad = [(i, j, dot(img[i], img[j]) // 4) for i in range(96) for j in adj[i] if i < j and dot(img[i], img[j]) != -4]
print("repo table: injective", len(set(table)) == 96, "| edges with inner product -1:", edges - len(bad), "of", edges)
print("repo table: mirror goes to negative root for", sum(img[tau[i]] == neg(img[i]) for i in range(96)), "of 96 vertices")
print("repo table: sign pairs inside the image:", sum(neg(v) in set(img) for v in img) // 2)

# ---- search for a map that does satisfy the stated definition ---------------
# Component e7 = 0 is 48 vertices; the mirror component is sent to the negatives.
comp = [i for i, l in enumerate(labels) if l[5] == 0]
order, seen = [], set()
frontier = [comp[0]]
while frontier:  # breadth-first order keeps constraints tight
    v = frontier.pop(0)
    if v in seen:
        continue
    seen.add(v)
    order.append(v)
    frontier += sorted(adj[v] - seen)
assert len(order) == 48
minus1 = {r: [s for s in roots if dot(r, s) == -4] for r in roots}
assign, used = {}, set()
strict = "--strict" in sys.argv


def ok(v, r):
    if r in used or neg(r) in used:
        return False
    for w, s in assign.items():
        d = dot(r, s)
        if w in adj[v]:
            if d != -4:
                return False
        elif strict and d == -4:
            return False
    return True


sys.setrecursionlimit(10000)
steps = [0]


def go(k):
    if k == 48:
        return True
    steps[0] += 1
    if steps[0] > 3_000_000:
        return False
    v = order[k]
    prev = [assign[w] for w in adj[v] if w in assign]
    cands = minus1[prev[0]] if prev else roots[:1]
    for r in cands:
        if ok(v, r):
            assign[v] = r
            used.add(r)
            if go(k + 1):
                return True
            del assign[v]
            used.discard(r)
    return False


found = go(0)
print("search (strict=%s): found=%s after %d steps" % (strict, found, steps[0]))
if found:
    phi = [None] * 96
    for v, r in assign.items():
        phi[v] = r
        phi[tau[v]] = neg(r)
    assert len(set(phi)) == 96
    assert all(dot(phi[i], phi[j]) == -4 for i in range(96) for j in adj[i])
    print("check: injective, every one of the", edges, "edges has inner product -1, mirror = negation")
    nonadj_m1 = sum(dot(phi[i], phi[j]) == -4 for i in range(96) for j in range(i) if j not in adj[i])
    print("non-adjacent pairs that also have inner product -1:", nonadj_m1)
    # ---- compare with the explorer's 48-class instance -----------------------
    line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
    D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
    reps = [tuple(r) for r in D["reps"]]
    cls = {}
    for c, r in enumerate(reps):
        cls[r] = c
        cls[neg(r)] = c
    image = sorted({cls[r] for r in phi})
    inst = sorted(c for b in D["blocks"] for c in b)
    cadj = lambda a, b: a != b and dot(reps[a], reps[b]) != 0
    inside = sorted({sum(cadj(c, x) for x in image) for c in image})
    outside = sorted({sum(cadj(c, x) for x in image) for c in range(120) if c not in image})
    print("image: %d classes; neighbours inside the image, per member:" % len(image), inside, "| per non-member:", outside)
    print("explorer instance A0 has inside [20] and outside [24]; image equals A0:", image == inst)
    json.dump({"phi": phi, "image_classes": image, "strict": strict}, open(sys.argv[3], "w"))
