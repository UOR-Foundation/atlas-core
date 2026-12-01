"""Replication of the configuration test (Q5) with a third null family. Integers only in the test itself.

The table, the score and the search are the code of structure_tests.py, loaded from that file unchanged.
Null families:
  one    random graphs with 20 links at each point (as before);
  two    the Atlas graph with 24 pairs of links rewired, and the decoy's graph (as before);
  three  NEW: graphs in which all 48 points are alike, built from a commutative group of order 48 and a random
         symmetric set of 20 steps (a Cayley graph). They are highly symmetric but are not the Atlas.
         Groups used in turn: Z48, Z2 x Z24, Z4 x Z12, Z2 x Z2 x Z12.
"Ahead" counts the nulls that score at least as well as the Atlas. Ties count against the Atlas.

Data: either saved integer states (<prefix>.npy and .json, as for the first test), or the keys of a larger model
(<file>.npz from the scale test): the facts the model knows, at the lowest saved layer, a sample of 250 drawn with
seed 5, each number rounded once to a multiple of 1/4096. 'planted' and 'plain' are made-up data for checking.
Usage: config_replication.py <states prefix | keys.npz | planted | plain> <atlas-core.json> <exact.json> <nulls per family> <out.json>
"""
import json, os, random, sys
import numpy as np
import blake3

source, core_path, exact_path, NULLS, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
here = os.path.dirname(os.path.abspath(__file__))
text = open(os.path.join(here, "structure_tests.py"), encoding="utf-8").read()
ns = {"__name__": "loaded", "sys": type("S", (), {"argv": ["", "plain", core_path, exact_path, str(NULLS), out]})}
head = text[text.index("import json"): text.index("# ------------------------------------------------------------------ Q7")]
exec(head.replace("source, core_path, exact_path, NULLS, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]",
                  "source, core_path, exact_path, NULLS, out = sys.argv[1:6]; NULLS = int(NULLS)"), ns)
made = text[text.index("# ------------------------------------------------------------------ data"): text.index('if source in ("planted", "plain"):')]
exec(made, ns)
I64, P = np.int64, ns["P"]
atlas, decoy = ns["atlas"], ns["decoy"]
graph_of, rewire, centred, squared_cosines, search = ns["graph_of"], ns["rewire"], ns["centred"], ns["squared_cosines"], ns["search"]

GROUPS = [(48,), (2, 24), (4, 12), (2, 2, 12)]


def cayley(shape, rng):
    """A graph on the group Z_a x Z_b x ... (order 48): x is linked to x + s for every step s in a symmetric set of 20 steps."""
    elems = [()]
    for m in shape:
        elems = [e + (v,) for e in elems for v in range(m)]
    neg = lambda e: tuple((-v) % m for v, m in zip(e, shape))
    zero = tuple(0 for _ in shape)
    classes = sorted({tuple(sorted((e, neg(e)))) for e in elems if e != zero})
    while True:
        rng.shuffle(classes)
        steps = set()
        for c in classes:
            if len(steps) + len(set(c)) <= 20:
                steps |= set(c)
            if len(steps) == 20:
                break
        if len(steps) == 20:
            break
    index = {e: i for i, e in enumerate(elems)}
    A = np.zeros((48, 48), dtype=I64)
    for e in elems:
        for s in steps:
            A[index[e], index[tuple((v + w) % m for v, w, m in zip(e, s, shape))]] = 1
    assert set(A.sum(1).tolist()) == {20} and (A == A.T).all() and not A.diagonal().any()
    return A


if source in ("planted", "plain"):
    T, _ = ns["made_up"](source == "planted")
    X = T if source == "planted" else centred(T)
    meta = {"source": source}
elif source.endswith(".npz"):
    K = np.load(source)
    layer = int(K["layers"][0])
    known = [i for i in range(len(K["known"])) if K["known"][i]]
    pick = sorted(random.Random(5).sample(known, min(250, len(known))))
    T = np.rint(K["L%d" % layer][pick].astype(np.float64) * 4096).astype(I64)
    X = centred(T)
    meta = {"source": os.path.basename(source), "layer": layer, "states": "blake3:" + blake3.blake3(T.tobytes()).hexdigest()}
else:
    T = np.load(source + ".npy")
    info = json.load(open(source + ".json", encoding="utf-8"))
    assert "blake3:" + blake3.blake3(T.tobytes()).hexdigest() == info["address"]
    X = centred(T)
    meta = {"source": os.path.basename(source), "states": info["address"], "block": info["block"]}
P("states", X.shape)
C = squared_cosines(X)
A0 = graph_of(atlas)
rng = random.Random(51)   # the same stream as the first test, so families one and two are the same graphs
one = [rewire(A0, ns["REWIRES_FULL"], rng) for _ in range(NULLS)]
two = [rewire(A0, ns["REWIRES_LIGHT"], rng) for _ in range(NULLS)] + [graph_of(decoy)]
rng3 = random.Random(93)
three = [cayley(GROUPS[n % len(GROUPS)], rng3) for n in range(NULLS)]
assert not any((A == A0).all() for A in three)
score = search(C, A0, 7)
res = dict(meta, facts=len(X), nulls_per_family=NULLS, atlas=score)
for name, fam in (("three", three), ("one", one), ("two", two)):
    s = [search(C, A, 7) for A in fam]
    res[name] = {"nulls": len(s), "ahead": sum(v <= score for v in s), "scores": sorted(s)}
    P("family %s: ahead %d of %d" % (name, res[name]["ahead"], len(s)))
    json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
