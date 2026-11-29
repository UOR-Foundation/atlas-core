"""The sealed code test, on the integer engine. Integers only: no floating-point value is created.

Question: when a model's hidden state is replaced by its Atlas code, does the model still behave
as if it held that state, and does the Atlas do better than codes of the same size without its
structure? Judged by the rules in CodeRules.lex.tex, sealed before this script was written.

Protocol, fixed here before any run:
- Facts: relations of the fact file with at least 20 different answers. To save time a float
  tool (prefilter_float.py) first lists facts the model probably knows; the first CAP of that
  list, in its fixed order, are read here. The float tool only narrows the list.
- A fact is known if the model's next token is the first token of its answer.
- State: the residual stream after block (3 * blocks + 5) // 10, at the last token of the subject.
- A swap (i -> j): same relation, different subject, different first answer token, both known.
  Write a vector at j's subject position; a hit is the model then giving i's first answer token.
- Conditions: self (i's own state), scramble (i's state with its coordinates permuted by a fixed
  permutation), and five codes of 96 vectors each, applied to the centred state 8 coordinates at
  a time in two stages: atlas, decoy, turned (the Atlas under a signed permutation of coordinates),
  random (48 random opposite pairs of integer vectors of the same length), fitted (96 vectors fitted
  to the training states).
- Coding: choose the code vector with the largest inner product (first on ties), keep an integer
  gain in units of 1/64, subtract, repeat once. All integer, half to even.
- Three splits by subject (60 percent to fit the mean and the fitted code); counts are pooled.
Usage: code_test.py <model folder> <candidates.json> <atlas-core.json> <exact.json> <cap> <swaps per split> <out.json>
"""
import json, random, sys, time
import numpy as np
import blake3
from tokenizers import Tokenizer
import stages as S
from intgpt2 import IntGPT2

folder, facts_path, core_path, exact_path = sys.argv[1:5]
CAP, SWAPS, out = int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
I64 = np.int64
P = lambda *a: print(*a, flush=True)
now = time.perf_counter_ns


# ---------------------------------------------------------------- codebooks (integers, norm 8 doubled)
def codebooks():
    cells = json.load(open(core_path, encoding="utf-8"))["object"]["cells"]
    atlas = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=I64)
    decoy = np.array(json.load(open(exact_path, encoding="utf-8"))["decoy_vectors"], dtype=I64)
    rng = random.Random(20261128)
    aset = {tuple(v) for v in atlas.tolist()}
    while True:
        perm = list(range(8))
        rng.shuffle(perm)
        sign = np.array([rng.choice((-1, 1)) for _ in range(8)], dtype=I64)
        turned = atlas[:, perm] * sign
        if len({tuple(v) for v in turned.tolist()} & aset) < 96:
            break
    # every integer vector with entries in -2..2 and squared length 8, one from each opposite pair
    pool = []

    def rec(pre, left):
        if len(pre) == 8:
            if left == 0 and next(x for x in pre if x != 0) > 0:
                pool.append(pre)
            return
        for x in (-2, -1, 0, 1, 2):
            if x * x <= left:
                rec(pre + (x,), left - x * x)

    rec((), 8)
    pick = rng.sample(pool, 48)
    rnd = np.array(pick + [tuple(-x for x in v) for v in pick], dtype=I64)
    books = {"atlas": atlas, "decoy": decoy, "turned": turned, "random": rnd}
    for k, b in books.items():
        assert b.shape == (96, 8) and ((b * b).sum(1) == 8).all(), k
    return books, len(pool)


def fit_code(chunks, rng):
    """96 vectors fitted to the training chunks by integer Lloyd steps on directions."""
    idx = rng.sample(range(len(chunks)), 96)
    C = chunks[idx].copy()
    for _ in range(8):
        n = (C * C).sum(1)
        scale = np.array([S.int_root(int(x) << 20, 40) for x in n], dtype=I64)  # 2^10 * length
        C = S.v_div_round(C << 20, np.maximum(scale, 1)[:, None])               # every length near 2^10
        assign = (chunks @ C.T).argmax(1)
        for k in range(96):
            m = chunks[assign == k]
            if len(m):
                C[k] = m.sum(0)
    n = (C * C).sum(1)
    scale = np.array([S.int_root(int(x) << 20, 40) for x in n], dtype=I64)
    return S.v_div_round(C << 20, np.maximum(scale, 1)[:, None])


def encode(x, book, stages=2):
    """Two-stage shape and gain code of a centred state, 8 coordinates at a time. Integers only."""
    chunks = x.reshape(-1, 8)
    norm = (book * book).sum(1)
    recon = np.zeros_like(chunks)
    res = chunks.copy()
    for _ in range(stages):
        s = res @ book.T
        k = s.argmax(1)
        best = s[np.arange(len(k)), k]
        gain = S.v_div_round(best * 64, norm[k])
        part = S.v_div_round(gain[:, None] * book[k], 64)
        recon += part
        res -= part
    return recon.reshape(-1)


# ---------------------------------------------------------------- facts and states
cand = json.load(open(facts_path, encoding="utf-8"))
facts = cand["candidates"][:CAP]
P("relations kept (at least 20 different answers):", len(cand["relations_kept"]), "| candidates read:", len(facts), "of", len(cand["candidates"]))
tok = Tokenizer.from_file(folder + "/tokenizer.json")
model = IntGPT2(folder)
block = (3 * model.layers + 5) // 10
P("model: %d blocks, width %d | state read after block %d | weights %s" % (model.layers, model.width, block, model.weights_address))
books, pool_size = codebooks()
P("code vectors available for the random code:", 2 * pool_size)

known = []
t0 = now()
for n, f in enumerate(facts):
    enc = tok.encode(f["prompt"])
    end = f["prompt"].rfind(f["subject"]) + len(f["subject"])
    pos = max(i for i, (a, b) in enumerate(enc.offsets) if b <= end and b > a)
    first = tok.encode(" " + f["answer"]).ids[0]
    scores, seen = model.forward(enc.ids, read_after=block)
    if model.choose(scores) == first:
        known.append({"fact": n, "ids": enc.ids, "pos": pos, "first": first, "state": seen[pos].copy(),
                      "relation": f["relation"], "subject": f["subject"]})
    if n % 25 == 0:
        P("  read %d/%d facts, known %d, %d s" % (n, len(facts), len(known), (now() - t0) // 10 ** 9))
P("known facts:", len(known), "of", len(facts))

names = ["self", "scramble", "atlas", "decoy", "turned", "random", "fitted"]
hits = {k: 0 for k in names}
swaps_total = 0
per_split = []
width = model.width
for split in range(3):
    srng = random.Random(100 + split)
    subjects = sorted({k["subject"] for k in known})
    srng.shuffle(subjects)
    train_s = set(subjects[: (6 * len(subjects)) // 10])
    train = [k for k in known if k["subject"] in train_s]
    test = [k for k in known if k["subject"] not in train_s]
    if len(train) < 20 or len(test) < 4:
        P("split", split, "skipped: train", len(train), "test", len(test))
        continue
    T = np.stack([k["state"] for k in train])
    total = T.sum(0)
    mean = S.v_div_round(total, len(train))
    centred = (T - mean).reshape(-1, 8)
    books["fitted"] = fit_code(centred, srng)
    scramble = list(range(width))
    srng.shuffle(scramble)
    pairs = [(a, b) for a in test for b in test
             if a["relation"] == b["relation"] and a["subject"] != b["subject"] and a["first"] != b["first"]]
    srng.shuffle(pairs)
    pairs = pairs[:SWAPS]
    h = {k: 0 for k in names}
    for a, b in pairs:
        x = a["state"] - mean
        vecs = {"self": a["state"], "scramble": a["state"][scramble]}
        for k in ("atlas", "decoy", "turned", "random", "fitted"):
            vecs[k] = mean + encode(x, books[k])
        for k in names:
            scores, _ = model.forward(b["ids"], replace=(block, b["pos"], vecs[k]))
            h[k] += model.choose(scores) == a["first"]
    for k in names:
        hits[k] += h[k]
    swaps_total += len(pairs)
    per_split.append({"split": split, "train": len(train), "test": len(test), "swaps": len(pairs), "hits": h})
    P("split %d: swaps %d hits %s  (%d s)" % (split, len(pairs), h, (now() - t0) // 10 ** 9))
res = {"model": folder, "weights": model.weights_address, "block": block, "facts": len(facts), "known": len(known),
       "swaps": swaps_total, "hits": {k: int(v) for k, v in hits.items()}, "per_split": per_split,
       "cap": CAP, "swaps_per_split": SWAPS}
json.dump(res, open(out, "w"), indent=1)
P("TOTAL swaps", swaps_total, "hits", res["hits"])
P("wrote", out)
