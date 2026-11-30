"""Round 3 of the code test, on the integer engine. Integers only: no floating-point value is created.

Why a third round. In round 2 the gate opened, and the Atlas code, used in the basis the state is
stored in, did no better than a decoy. A fair objection: the claim allows the model its own basis.
Round 3 lets each code be turned to fit the model, by an exactly orthogonal integer rotation in
each 8-dimensional chunk (align.py), fitted on the fitting part of each split and never on the swaps.

Protocol, fixed before any run. Everything is as in round 2 except the conditions:
- self, scramble: as before.
- atlas, decoy, random: each turned to the fitting states by the same search (align.py).
- turned: the Atlas in the stored basis with no fitting, in a fixed turned position: the round 2 condition.
- fitted: a code fitted to the states, as before.
Block and number of stages are chosen on the selection half exactly as in round 2.
Also recorded, as description only: what each code leaves over, as an exact squared distance, on the
states of the swap part of each split. The verdict uses hit counts only.
Judged by the rules sealed for round 1 (CodeRules.lex.tex), unchanged.
Usage: code_test3.py <model folder> <candidates.json> <atlas-core.json> <exact.json> <cap> <blocks step> <selection pairs> <swaps per split> <out.json>
"""
import json, random, sys, time
import numpy as np
import blake3
from tokenizers import Tokenizer
import stages as S
from intgpt2 import IntGPT2
import align as A

folder, cand_path, core_path, exact_path = sys.argv[1:5]
CAP, STEP, SEL_PAIRS, SWAPS, out = int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]), sys.argv[9]
I64 = np.int64
P = lambda *a: print(*a, flush=True)
now = time.perf_counter_ns
t0 = now()
secs = lambda: (now() - t0) // 10 ** 9


class Engine(IntGPT2):
    def forward_all(self, tokens):
        """Scores, and the residual stream at the last position after every block."""
        T = len(tokens)
        x = S.v_round_shift(self.w["wte.weight"][tokens] + self.w["wpe.weight"][:T], S.W_BITS - S.A_BITS)
        seen = []
        for layer in range(self.layers):
            x = x + self._attend(self._norm(x, "h.%d.ln_1" % layer), layer)
            m = self._linear(self._norm(x, "h.%d.ln_2" % layer), "h.%d.mlp.c_fc.weight" % layer, "h.%d.mlp.c_fc.bias" % layer)
            x = x + self._linear(S.v_gelu(m), "h.%d.mlp.c_proj.weight" % layer, "h.%d.mlp.c_proj.bias" % layer)
            seen.append(x[-1].copy())
        last = self._norm(x[-1:], "ln_f")[0]
        return self.w["wte.weight"] @ last, seen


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
    return {"atlas": atlas, "decoy": decoy, "turned": turned, "random": rnd}


def fit_code(chunks, rng):
    idx = rng.sample(range(len(chunks)), 96)
    C = chunks[idx].copy()
    for _ in range(8):
        n = (C * C).sum(1)
        scale = np.array([S.int_root(int(x) << 20, 40) for x in n], dtype=I64)
        C = S.v_div_round(C << 20, np.maximum(scale, 1)[:, None])
        assign = (chunks @ C.T).argmax(1)
        for k in range(96):
            m = chunks[assign == k]
            if len(m):
                C[k] = m.sum(0)
    n = (C * C).sum(1)
    scale = np.array([S.int_root(int(x) << 20, 40) for x in n], dtype=I64)
    return S.v_div_round(C << 20, np.maximum(scale, 1)[:, None])


def encode(x, book, stages):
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


def pairs_of(items, rng, limit):
    ps = [(a, b) for a in items for b in items
          if a["relation"] == b["relation"] and a["subject"] != b["subject"] and a["first"] != b["first"]]
    rng.shuffle(ps)
    return ps[:limit]


facts = json.load(open(cand_path, encoding="utf-8"))["candidates"][:CAP]
subjects = sorted({f["subject"] for f in facts})
random.Random(999).shuffle(subjects)
selection = set(subjects[: len(subjects) // 2])
tok = Tokenizer.from_file(folder + "/tokenizer.json")
model = Engine(folder)
books = codebooks()
P("model: %d blocks, width %d | candidates %d | subjects: selection %d, test %d"
  % (model.layers, model.width, len(facts), len(selection), len(subjects) - len(selection)))

known = {"selection": [], "test": []}
for n, f in enumerate(facts):
    ids = tok.encode(f["prompt"]).ids
    first = tok.encode(" " + f["answer"]).ids[0]
    scores, seen = model.forward_all(ids)
    if model.choose(scores) == first:
        half = "selection" if f["subject"] in selection else "test"
        known[half].append({"ids": ids, "first": first, "states": seen, "relation": f["relation"], "subject": f["subject"]})
    if n % 25 == 0:
        P("  read %d/%d, known selection %d test %d, %d s" % (n, len(facts), len(known["selection"]), len(known["test"]), secs()))
P("known: selection %d, test %d" % (len(known["selection"]), len(known["test"])))


def hit(a, b, block, vec):
    scores, _ = model.forward(b["ids"], replace=(block, len(b["ids"]) - 1, vec))
    return model.choose(scores) == a["first"]


# ---------------------------------------------------------------- selection half: block, then stages
sel_pairs = pairs_of(known["selection"], random.Random(5), SEL_PAIRS)
blocks = list(range(STEP, model.layers + 1, STEP))
by_block = {}
block = None
for b in blocks:
    h = sum(hit(x, y, b, x["states"][b - 1]) for x, y in sel_pairs)
    by_block[b] = h
    P("selection: block %2d own state %d of %d (%d s)" % (b, h, len(sel_pairs), secs()))
    if block is None and 2 * h >= len(sel_pairs):
        block = b
        break
if block is None:
    block = max(blocks, key=lambda b: (by_block[b], -b))
T = np.stack([k["states"][block - 1] for k in known["selection"]])
mean_s = S.v_div_round(T.sum(0), len(T))
fitted_s = fit_code((T - mean_s).reshape(-1, 8), random.Random(6))
own = by_block[block]
by_stage = {}
for st in (1, 2, 3):
    by_stage[st] = sum(hit(x, y, block, mean_s + encode(x["states"][block - 1] - mean_s, fitted_s, st)) for x, y in sel_pairs)
    P("selection: %d stage(s), fitted code %d of %d (%d s)" % (st, by_stage[st], len(sel_pairs), secs()))
stages = min((1, 2, 3), key=lambda st: (abs(2 * by_stage[st] - own), st))
choice = {"block": block, "stages": stages, "own_by_block": by_block, "fitted_by_stage": by_stage, "selection_pairs": len(sel_pairs)}
choice["address"] = "blake3:" + blake3.blake3(json.dumps(choice, sort_keys=True).encode()).hexdigest()
json.dump(choice, open(out.replace(".json", "-choice.json"), "w"), indent=1)
P("CHOSEN on the selection half: block %d, %d stage(s). Recorded before the test: %s" % (block, stages, choice["address"]))

# ---------------------------------------------------------------- test half
names = ["self", "scramble", "atlas", "decoy", "turned", "random", "fitted"]
hits = {k: 0 for k in names}
total, per_split = 0, []
for split in range(3):
    srng = random.Random(100 + split)
    subs = sorted({k["subject"] for k in known["test"]})
    srng.shuffle(subs)
    fit_s = set(subs[: (6 * len(subs)) // 10])
    fit = [k for k in known["test"] if k["subject"] in fit_s]
    rest = [k for k in known["test"] if k["subject"] not in fit_s]
    if len(fit) < 20 or len(rest) < 4:
        P("split", split, "skipped: fit", len(fit), "rest", len(rest))
        continue
    Tm = np.stack([k["states"][block - 1] for k in fit])
    mean = S.v_div_round(Tm.sum(0), len(fit))
    books["fitted"] = fit_code((Tm - mean).reshape(-1, 8), srng)
    scramble = list(range(model.width))
    srng.shuffle(scramble)
    ps = pairs_of(rest, srng, SWAPS)
    fit_chunks = (Tm - mean).reshape(len(fit), -1, 8)
    count = fit_chunks.shape[1]
    turned_books, record = {}, {}
    for k in ("atlas", "decoy", "random"):
        Bs, Ds, Ns, Ms = A.fit_book(fit_chunks, books[k])
        turned_books[k] = (Bs, Ds)
        record[k] = {"moves": [len(m) for m in Ms], "largest_denominator": int(Ds.max()),
                     "address": "blake3:" + blake3.blake3(Ns.tobytes() + Ds.tobytes()).hexdigest()}
        P("  split %d: %s turned, moves per chunk %d to %d (%d s)" % (split, k, min(record[k]["moves"]), max(record[k]["moves"]), secs()))
    turned_books["turned"] = A.identity_book(books["turned"], count)
    rest_states = [k["states"][block - 1] for k in rest]
    whole = sum(int(v) * int(v) for st in rest_states for v in (st - mean))
    over = {k: A.left_over(rest_states, mean, turned_books[k][0], turned_books[k][1], 8, stages) for k in turned_books}
    over["fitted"] = sum(int(v) * int(v) for st in rest_states for v in ((st - mean) - encode(st - mean, books["fitted"], stages)))
    P("  split %d: left over per 1000: %s" % (split, {k: 1000 * v // whole for k, v in over.items()}))
    h = {k: 0 for k in names}
    for a, b in ps:
        st = a["states"][block - 1]
        vecs = {"self": st, "scramble": st[scramble]}
        for k in ("atlas", "decoy", "turned", "random"):
            vecs[k] = mean + A.encode(st - mean, turned_books[k][0], turned_books[k][1], 8, stages)
        vecs["fitted"] = mean + encode(st - mean, books["fitted"], stages)
        for k in names:
            h[k] += hit(a, b, block, vecs[k])
    for k in names:
        hits[k] += h[k]
    total += len(ps)
    per_split.append({"split": split, "fit": len(fit), "rest": len(rest), "swaps": len(ps), "hits": h,
                      "left_over": {k: str(v) for k, v in over.items()}, "whole": str(whole), "rotations": record})
    P("split %d: swaps %d hits %s (%d s)" % (split, len(ps), h, secs()))
res = {"model": folder, "weights": model.weights_address, "block": block, "stages": stages, "choice": choice,
       "known_selection": len(known["selection"]), "known_test": len(known["test"]),
       "swaps": total, "hits": {k: int(v) for k, v in hits.items()}, "per_split": per_split}
json.dump(res, open(out, "w"), indent=1)
P("TOTAL swaps", total, "hits", res["hits"])
P("wrote", out)
