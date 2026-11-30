"""Q5 (configuration) and Q7 (blocks) of the applied brief, on saved states. Integers only: no floating-point value is created.

Q5. Is the Atlas's table of inner products present among a model's states?
  The Atlas is 48 lines (a cell and its opposite). Between two different lines the squared cosine is 0 or 1/4,
  and each line has exactly 20 others at 1/4. So the table is a graph on 48 points with 20 links at each point.
  Score of a table: the smallest total squared difference found, by a fixed search, between the table and the
  squared cosines of 48 chosen states (states centred on their mean). Lower is better.
  Nulls, each through the identical search with the identical stream of proposals:
    family one: random graphs with 20 links at each point (same census, no structure);
    family two: the Atlas graph with 24 pairs of links rewired (near copies), and the decoy's graph.
Q7. Do the forced blocks of 24 (the scopes) predict anything?
  Each 8-number chunk of each state is sent to its nearest cell. Prediction fixed in advance: two facts of the same
  relation fall in the same scope more often than two facts of different relations.
  Score: (agreements among same-relation pairs) * (number of different-relation pairs)
       - (agreements among different-relation pairs) * (number of same-relation pairs). Higher is better.
  Nulls:
    family one: the same cells, split at random into four groups of 12 opposite pairs;
    family two: the Atlas turned by a random signed permutation of the axes, with its own scopes.
In both questions "ahead" counts the nulls that score at least as well as the Atlas. Ties count against the Atlas.
Usage: structure_tests.py <states prefix | planted | plain> <atlas-core.json> <exact.json> <nulls per family> <out.json>
"""
import json, random, sys
import numpy as np
import blake3

I64 = np.int64
ONE = 65536
QUARTER = 16384
RESTARTS, PROPOSALS = 4, 100000
REWIRES_LIGHT, REWIRES_FULL = 24, 2000

source, core_path, exact_path, NULLS, out = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
cells = json.load(open(core_path, encoding="utf-8"))["object"]["cells"]
atlas = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=I64)
scope = np.array([c["coordinate"]["scope"] for c in cells], dtype=I64)
decoy = np.array(json.load(open(exact_path, encoding="utf-8"))["decoy_vectors"], dtype=I64)
P = lambda *a: print(*a, flush=True)


# ------------------------------------------------------------------ shared
def lines_of(book):
    """One cell from each opposite pair, and for every cell the number of its line."""
    first, where, line = [], {}, []
    for i, v in enumerate(book.tolist()):
        key = tuple(v) if tuple(v) in where else tuple(-x for x in v)
        if key not in where:
            where[tuple(v)] = len(first)
            first.append(i)
            key = tuple(v)
        line.append(where[key])
    return first, np.array(line, dtype=I64)


def graph_of(book):
    first, _ = lines_of(book)
    L = book[first]
    Q = (L @ L.T) ** 2
    A = (Q == 16).astype(I64)
    assert len(first) == 48 and set(np.unique(Q).tolist()) == {0, 16, 64} and set(A.sum(1).tolist()) == {20}
    return A


def rewire(A, count, rng):
    A = A.copy()
    done = 0
    while done < count:
        a, b, c, d = (rng.randrange(48) for _ in range(4))
        if len({a, b, c, d}) == 4 and A[a, b] and A[c, d] and not A[a, c] and not A[b, d]:
            A[a, b] = A[b, a] = A[c, d] = A[d, c] = 0
            A[a, c] = A[c, a] = A[b, d] = A[d, b] = 1
            done += 1
    assert set(A.sum(1).tolist()) == {20} and (A == A.T).all() and not A.diagonal().any()
    return A


def centred(T):
    n = len(T)
    total = T.sum(0)
    mean = (2 * total + n) // (2 * n)
    return T - mean


# ------------------------------------------------------------------ Q5
def squared_cosines(X):
    """Squared cosine between every two rows, as an integer out of 65536, computed exactly then floored once."""
    H = X >> 12
    L = X - (H << 12)
    hh, hl, ll = (H @ H.T).astype(object), (H @ L.T).astype(object), (L @ L.T).astype(object)
    G = hh * (1 << 24) + (hl + hl.T) * (1 << 12) + ll
    n = len(X)
    C = np.zeros((n, n), dtype=I64)
    for a in range(n):
        for b in range(n):
            den = int(G[a][a]) * int(G[b][b])
            C[a, b] = (int(G[a][b]) ** 2 * ONE) // den if den else 0
    return C


def search(C, A, seed):
    """Smallest total squared difference found between the table and the squared cosines of 48 chosen rows."""
    n = len(C)
    W = A * QUARTER
    off = 1 - np.eye(48, dtype=I64)
    best = None
    for restart in range(RESTARTS):
        rng = random.Random(seed * 1000 + restart)
        f = np.array(rng.sample(range(n), 48), dtype=I64)
        owner = -np.ones(n, dtype=I64)
        owner[f] = np.arange(48)
        cost = int((((C[np.ix_(f, f)] - W) ** 2) * off).sum()) // 2
        for _ in range(PROPOSALS):
            i, s = rng.randrange(48), rng.randrange(n)
            k = int(owner[s])
            if k == i:
                continue
            if k < 0:
                new = (C[s, f] - W[i]) ** 2
                old = (C[f[i], f] - W[i]) ** 2
                delta = int(new.sum() - new[i] - old.sum() + old[i])
                if delta < 0:
                    owner[f[i]], owner[s] = -1, i
                    f[i] = s
                    cost += delta
            else:
                keep = np.ones(48, dtype=bool)
                keep[i] = keep[k] = False
                fi, fk = C[f[i], f][keep], C[f[k], f][keep]
                wi, wk = W[i][keep], W[k][keep]
                delta = int(((fk - wi) ** 2).sum() + ((fi - wk) ** 2).sum() - ((fi - wi) ** 2).sum() - ((fk - wk) ** 2).sum())
                if delta < 0:
                    owner[f[i]], owner[f[k]] = k, i
                    f[i], f[k] = f[k], f[i]
                    cost += delta
        check = int((((C[np.ix_(f, f)] - W) ** 2) * off).sum()) // 2
        assert check == cost
        best = cost if best is None else min(best, cost)
    return best


def q5(X):
    C = squared_cosines(X)
    A0 = graph_of(atlas)
    rng = random.Random(51)
    one = [rewire(A0, REWIRES_FULL, rng) for _ in range(NULLS)]
    two = [rewire(A0, REWIRES_LIGHT, rng) for _ in range(NULLS)] + [graph_of(decoy)]
    score = search(C, A0, 7)
    s1 = [search(C, A, 7) for A in one]
    P("  Q5 family one done")
    s2 = [search(C, A, 7) for A in two]
    return {"atlas": score, "decoy": s2[-1],
            "one": {"nulls": len(s1), "ahead": sum(v <= score for v in s1), "scores": sorted(s1)},
            "two": {"nulls": len(s2), "ahead": sum(v <= score for v in s2), "scores": sorted(s2)}}


# ------------------------------------------------------------------ Q7
def q7(X, relations):
    n = len(X)
    chunks = X[:, : (X.shape[1] // 8) * 8].reshape(n, -1, 8)
    rel = np.array([sorted(set(relations)).index(r) for r in relations])
    same = (rel[:, None] == rel[None, :]) & ~np.eye(n, dtype=bool)
    diff = rel[:, None] != rel[None, :]
    count = chunks.shape[1]
    n_same, n_diff = int(same.sum()) * count, int(diff.sum()) * count
    assert n_same > 0 and n_diff > 0

    def cells_for(book):
        return np.einsum("nci,ki->nck", chunks, book).argmax(2)

    def score(code, group):
        g = group[code]
        agree = np.zeros((n, n), dtype=I64)
        for v in range(4):
            m = (g == v).astype(I64)
            agree += m @ m.T
        return int(agree[same].sum()) * n_diff - int(agree[diff].sum()) * n_same

    assert [int((scope == v).sum()) for v in range(4)] == [24, 24, 24, 24]
    code = cells_for(atlas)
    base = score(code, scope)
    _, line = lines_of(atlas)
    rng = random.Random(71)
    s1 = []
    for _ in range(NULLS):
        order = list(range(48))
        rng.shuffle(order)
        of_line = np.zeros(48, dtype=I64)
        for place, ln in enumerate(order):
            of_line[ln] = place // 12
        s1.append(score(code, of_line[line]))
    s2 = []
    aset = {tuple(v) for v in atlas.tolist()}
    while len(s2) < NULLS:
        perm = list(range(8))
        rng.shuffle(perm)
        sign = np.array([rng.choice((-1, 1)) for _ in range(8)], dtype=I64)
        turned = atlas[:, perm] * sign
        if len({tuple(v) for v in turned.tolist()} & aset) == 96:
            continue
        s2.append(score(cells_for(turned), scope))
    return {"atlas": base, "pairs_same_relation": int(same.sum()) // 2, "pairs_different_relation": int(diff.sum()) // 2, "chunks": count,
            "one": {"nulls": len(s1), "ahead": sum(v >= base for v in s1), "scores": sorted(s1)},
            "two": {"nulls": len(s2), "ahead": sum(v >= base for v in s2), "scores": sorted(s2)}}


# ------------------------------------------------------------------ data
def made_up(planted):
    """Planted: 48 states along the Atlas lines and relations that decide the scope. Plain: no structure."""
    rng = random.Random(3)
    first, _ = lines_of(atlas)
    rows, relations = [], []
    by_scope = [np.flatnonzero(scope == v) for v in range(4)]
    for n in range(160):
        r = n % 4
        v = np.array([sum(rng.randrange(-1000, 1001) for _ in range(6)) for _ in range(64)], dtype=I64)
        if planted:
            for c in range(8):
                v[8 * c: 8 * c + 8] = atlas[rng.choice(by_scope[r])] * rng.randrange(1500, 3000) + v[8 * c: 8 * c + 8] // 4
        rows.append(v)
        relations.append("r%d" % r)
    T = np.stack(rows)
    if planted:
        for i, cell in enumerate(first):
            T[i] = 0
            T[i, :8] = atlas[cell] * 4000
            T[i] += np.array([rng.randrange(-300, 301) for _ in range(64)], dtype=I64)
    return T, relations


if source in ("planted", "plain"):
    T, relations = made_up(source == "planted")
    X = T if source == "planted" else centred(T)
    meta = {"source": source}
else:
    T = np.load(source + ".npy")
    info = json.load(open(source + ".json", encoding="utf-8"))
    assert "blake3:" + blake3.blake3(T.tobytes()).hexdigest() == info["address"]
    relations = [r["relation"] for r in info["rows"]]
    X = centred(T)
    meta = {"source": source.replace(chr(92), "/").split("/")[-1], "states": info["address"], "block": info["block"], "weights": info["weights"]}
P("states", X.shape, "relations", len(set(relations)))
res = dict(meta, facts=len(X), nulls_per_family=NULLS)
res["q7"] = q7(X, relations)
P("Q7: atlas", res["q7"]["atlas"], "ahead", res["q7"]["one"]["ahead"], "of", res["q7"]["one"]["nulls"], "and", res["q7"]["two"]["ahead"], "of", res["q7"]["two"]["nulls"])
res["q5"] = q5(X)
P("Q5: atlas", res["q5"]["atlas"], "decoy", res["q5"]["decoy"], "ahead", res["q5"]["one"]["ahead"], "of", res["q5"]["one"]["nulls"], "and", res["q5"]["two"]["ahead"], "of", res["q5"]["two"]["nulls"])
json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
