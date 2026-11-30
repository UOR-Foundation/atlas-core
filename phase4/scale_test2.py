"""SECOND ATTEMPT (see SCALE-TEST-2-DESIGN.md). Identical to scale_test.py except the two numbers marked below.
The scale test: Plato's Key transfer between models of 1.5 billion parameters or more, then the Atlas question.
Floating point, declared as an instrument for this test only. Counts are whole numbers; the verdict is computed elsewhere.

Two steps, so only one model is in memory at a time:
  keys      <model dir> <facts.jsonl> <out.npz>
            run every fact once; save the key (state at the last subject token) at each candidate layer, and whether the fact is known.
  transfer  <recipient dir> <facts.jsonl> <recipient keys.npz> <donor keys.npz> <atlas-core.json> <exact.json> <out.jsonl>
            for one direction donor -> recipient. Appends one row per seed; finished seeds are skipped on restart.

Protocol, fixed before any run:
- Facts: at most PER_RELATION per relation, sampled with seed 0. A fact is known if the model's next token is the first token of the answer.
- Relations kept for a direction: those with at least MIN_ANSWERS different answers among the facts both models know.
- Subjects are split 60/20/20 into train, validation, test, per seed. Maps are fitted on train only.
- Layers: candidates at 22 to 38 percent of depth, every second one. The pair of layers is chosen once, on the validation swaps of seed 0.
- Map: centred Procrustes rotation plus one scale. A swap writes the mapped donor key at the recipient's last subject token.
- A hit: the recipient, on another fact of the same relation with a different subject and answer, produces the donor fact's answer.
- Conditions per swap:
    self      the rotated key, uncoded (the ceiling for the codes)
    scramble  the key under a random rotation, taken in turn from a pool of 20
    own       the recipient's own key for the donor fact (reported, not used by the rules)
    atlas, decoy, random   the rotated key coded by 96 vectors per chunk of 8 numbers, one stage, each code turned to fit
                           the recipient's training keys by a full rotation per chunk (fit_rotations)
    turned    the Atlas in a fixed turned position, not fitted
    fitted    a code of 96 vectors fitted to the recipient's training keys
"""
import json, math, os, random, sys
import numpy as np
import torch

PER_RELATION, MIN_ANSWERS = 100000, 10   # second attempt: every fact, relations with at least 10 different answers
SEEDS, MAX_VAL, MAX_TEST = 4, 40, 75
ALIGN_ROUNDS, KMEANS_ROUNDS = 15, 15
SMOKE = os.environ.get("SCALE_SMOKE") == "1"
MIN_TRAIN, MIN_TEST = 100, 5
if SMOKE:
    PER_RELATION, MIN_ANSWERS, SEEDS, MAX_VAL, MAX_TEST, MIN_TRAIN, MIN_TEST = 80, 3, 1, 4, 4, 8, 2
torch.set_num_threads(int(os.environ.get("SCALE_THREADS", "12")))
P = lambda *a: print(*a, flush=True)


def load_facts(path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    rng = random.Random(0)
    by = {}
    for r in rows:
        by.setdefault(r["relation"], []).append(r)
    return [r for rel in sorted(by) for r in rng.sample(by[rel], min(PER_RELATION, len(by[rel])))]


class LM:
    def __init__(self, name):
        from transformers import AutoTokenizer, AutoModelForCausalLM
        self.tok = AutoTokenizer.from_pretrained(name, local_files_only=True)
        self.model = AutoModelForCausalLM.from_pretrained(name, local_files_only=True, dtype=torch.float32).eval()
        m = self.model
        self.blocks = m.model.layers if hasattr(m, "model") and hasattr(m.model, "layers") else m.transformer.h
        self.L = len(self.blocks)
        lo, hi = math.ceil(0.22 * self.L), math.floor(0.38 * self.L)
        self.layers = list(range(max(1, lo), max(lo, hi) + 1, 2)) or [max(1, lo)]

    def encode(self, prompt, subject):
        enc = self.tok(prompt, return_offsets_mapping=True, return_tensors="pt")
        end = prompt.rfind(subject) + len(subject)
        offs = enc.pop("offset_mapping")[0].tolist()
        pos = max(i for i, (a, b) in enumerate(offs) if b <= end and b > a)
        return dict(enc), pos

    def first(self, answer):
        return self.tok(" " + answer, add_special_tokens=False)["input_ids"][0]

    @torch.no_grad()
    def run(self, prompt, subject, patch=None):
        enc, pos = self.encode(prompt, subject)
        handle = None
        if patch is not None:
            layer, vec = patch
            v = torch.as_tensor(vec, dtype=torch.float32)

            def hook(_m, _i, out):
                h = out[0] if isinstance(out, tuple) else out
                h[0, pos] = v
                return out
            handle = self.blocks[layer - 1].register_forward_hook(hook)
        try:
            out = self.model(**enc, output_hidden_states=patch is None)
        finally:
            if handle:
                handle.remove()
        nxt = int(out.logits[0, -1].argmax())
        keys = None if patch is not None else {l: out.hidden_states[l][0, pos].float().numpy() for l in self.layers}
        return keys, nxt


# ---------------------------------------------------------------- step 1: keys
if sys.argv[1] == "keys":
    name, facts_path, out = sys.argv[2:5]
    facts = load_facts(facts_path)
    lm = LM(name)
    keys, known = {l: [] for l in lm.layers}, []
    for n, f in enumerate(facts):
        k, nxt = lm.run(f["prompt"], f["subject"])
        for l in lm.layers:
            keys[l].append(k[l])
        known.append(nxt == lm.first(f["answer"]))
        if n % 200 == 0:
            P("  %s: %d/%d known %d" % (name, n, len(facts), sum(known)))
    np.savez(out, known=np.array(known), layers=np.array(lm.layers), **{"L%d" % l: np.stack(v) for l, v in keys.items()})
    P("wrote", out, "known", sum(known), "of", len(facts), "layers", lm.layers)
    sys.exit(0)


# ---------------------------------------------------------------- step 2: transfer
def procrustes(ZA, ZB):
    muA, muB = ZA.mean(0), ZB.mean(0)
    A, B = ZA - muA, ZB - muB
    U, _, Vt = np.linalg.svd(B.T @ A, full_matrices=False)
    return muA, muB, U @ Vt, np.linalg.norm(B) / max(np.linalg.norm(A), 1e-12)


def random_semi_orthogonal(dB, dA, rng):
    q, _ = np.linalg.qr(rng.standard_normal((max(dA, dB), max(dA, dB))))
    return q[:dB, :dA]


def codebooks(core_path, exact_path):
    cells = json.load(open(core_path, encoding="utf-8"))["object"]["cells"]
    atlas = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=np.float64)
    decoy = np.array(json.load(open(exact_path, encoding="utf-8"))["decoy_vectors"], dtype=np.float64)
    rng = random.Random(20261128)  # the same turned copy and random code as rounds 2 and 3
    aset = {tuple(v) for v in atlas.tolist()}
    while True:
        perm = list(range(8))
        rng.shuffle(perm)
        sign = np.array([rng.choice((-1, 1)) for _ in range(8)], dtype=np.float64)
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
    rnd = np.array(pick + [tuple(-x for x in v) for v in pick], dtype=np.float64)
    unit = lambda B: B / np.linalg.norm(B, axis=1, keepdims=True)
    return {"atlas": unit(atlas), "decoy": unit(decoy), "turned": unit(turned), "random": unit(rnd)}


def fit_rotations(X, book):
    """X: (n, C, 8) training chunks. One orthogonal 8x8 matrix per chunk, turning the code to keep the most of X."""
    C = X.shape[1]
    Q = np.broadcast_to(np.eye(8), (C, 8, 8)).copy()
    for _ in range(ALIGN_ROUNDS):
        B = np.einsum("cij,kj->cki", Q, book)                  # turned code, (C, 96, 8)
        s = np.einsum("nci,cki->nck", X, B)
        k = s.argmax(2)
        g = np.take_along_axis(s, k[:, :, None], 2)[:, :, 0]
        M = np.einsum("nci,ncj->cij", X, g[:, :, None] * book[k])  # sum of x (g b)^T
        U, _, Vt = np.linalg.svd(M)
        Q = U @ Vt
    return np.einsum("cij,kj->cki", Q, book)


def fit_code(chunks, rng):
    """96 unit vectors fitted to the pooled chunks (rows), by assignment to the largest inner product."""
    Cb = chunks[rng.choice(len(chunks), 96, replace=False)].copy()
    for _ in range(KMEANS_ROUNDS):
        Cb = Cb / np.maximum(np.linalg.norm(Cb, axis=1, keepdims=True), 1e-12)
        a = (chunks @ Cb.T).argmax(1)
        for k in range(96):
            m = chunks[a == k]
            if len(m):
                Cb[k] = m.sum(0)
    return Cb / np.maximum(np.linalg.norm(Cb, axis=1, keepdims=True), 1e-12)


def encode(x, B):
    """x: (width,). B: (C, 96, 8) unit code per chunk. One stage: the nearest code vector with a free gain."""
    ch = x.reshape(-1, 8)
    s = np.einsum("ci,cki->ck", ch, B)
    k = s.argmax(1)
    rows = np.arange(len(ch))
    return (s[rows, k][:, None] * B[rows, k]).reshape(-1)


rec_dir, facts_path, rec_keys, don_keys, core_path, exact_path, out = sys.argv[2:9]
facts = load_facts(facts_path)
KB, KA = np.load(rec_keys), np.load(don_keys)
assert len(KB["known"]) == len(facts) == len(KA["known"])
both = [i for i in range(len(facts)) if KA["known"][i] and KB["known"][i]]
answers = {}
for i in both:
    answers.setdefault(facts[i]["relation"], set()).add(facts[i]["answer"])
kept_rel = sorted(r for r, a in answers.items() if len(a) >= MIN_ANSWERS)
both = [i for i in both if facts[i]["relation"] in kept_rel]
P("both know %d facts in %d kept relations: %s" % (len(both), len(kept_rel), kept_rel))
subjects = sorted({facts[i]["subject"] for i in both})
done = set()
if os.path.exists(out):
    done = {json.loads(l)["seed"] for l in open(out, encoding="utf-8") if l.strip() and "seed" in json.loads(l)}
if len(done) >= SEEDS:
    P("all seeds done")
    sys.exit(0)
lm = LM(rec_dir)
books = codebooks(core_path, exact_path)
NAMES = ["self", "scramble", "own", "atlas", "decoy", "turned", "random", "fitted"]


def partners(idx, rng):
    outp = []
    for i in idx:
        c = [j for j in idx if facts[j]["relation"] == facts[i]["relation"]
             and facts[j]["subject"] != facts[i]["subject"] and facts[j]["answer"] != facts[i]["answer"]]
        if c:
            outp.append((i, c[rng.integers(len(c))]))
    return outp


def hit(i, j, lB, vec):
    _, nxt = lm.run(facts[j]["prompt"], facts[j]["subject"], patch=(lB, vec))
    return nxt == lm.first(facts[i]["answer"])


def split(seed):
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(subjects))
    c1, c2 = int(0.6 * len(subjects)), int(0.8 * len(subjects))
    part = {subjects[s]: ("train" if r < c1 else "val" if r < c2 else "test") for r, s in enumerate(order)}
    get = lambda name: [i for i in both if part[facts[i]["subject"]] == name]
    return rng, get("train"), get("val"), get("test")


# layers: chosen once, on the validation swaps of seed 0
choice_path = out + ".layers.json"
if os.path.exists(choice_path):
    lA, lB = json.load(open(choice_path))["layers"]
else:
    rng, tr, va, te = split(0)
    vp = partners(va, rng)[:MAX_VAL]
    best = None
    for a in KA["layers"].tolist():
        for b in KB["layers"].tolist():
            muA, muB, R, s = procrustes(KA["L%d" % a][tr], KB["L%d" % b][tr])
            h = sum(hit(i, j, b, muB + s * (KA["L%d" % a][i] - muA) @ R.T) for i, j in vp)
            P("  layers %d -> %d: %d of %d" % (a, b, h, len(vp)))
            if best is None or h > best[0]:
                best = (h, a, b)
    lA, lB = best[1], best[2]
    json.dump({"layers": [lA, lB], "validation_hits": best[0], "validation_swaps": len(vp)}, open(choice_path, "w"))
P("layers chosen: donor %d, recipient %d" % (lA, lB))
ZA, ZB = KA["L%d" % lA], KB["L%d" % lB]

for seed in range(SEEDS):
    if seed in done:
        continue
    rng, tr, va, te = split(seed)
    if len(tr) < MIN_TRAIN or len(te) < MIN_TEST:
        P("seed %d skipped: train %d test %d" % (seed, len(tr), len(te)))
        continue
    muA, muB, R, s = procrustes(ZA[tr], ZB[tr])
    pool = [random_semi_orthogonal(ZB.shape[1], ZA.shape[1], rng) for _ in range(20)]
    Xtr = (ZB[tr] - muB).reshape(len(tr), -1, 8).astype(np.float64)
    count = Xtr.shape[1]
    turned_books = {k: fit_rotations(Xtr, books[k]) for k in ("atlas", "decoy", "random")}
    turned_books["turned"] = np.broadcast_to(books["turned"], (count, 96, 8))
    turned_books["fitted"] = np.broadcast_to(fit_code(Xtr.reshape(-1, 8), rng), (count, 96, 8))
    pairs = partners(te, rng)[:MAX_TEST]
    hits = {k: 0 for k in NAMES}
    left = {k: 0.0 for k in turned_books}
    whole = 0.0
    for n, (i, j) in enumerate(pairs):
        z = s * (ZA[i] - muA) @ R.T
        whole += float(z @ z)
        vecs = {"self": muB + z, "scramble": muB + s * (ZA[i] - muA) @ pool[n % 20].T, "own": ZB[i]}
        for k, B in turned_books.items():
            c = encode(z.astype(np.float64), B)
            left[k] += float((z - c) @ (z - c))
            vecs[k] = muB + c
        for k in NAMES:
            hits[k] += bool(hit(i, j, lB, vecs[k]))
    row = {"seed": seed, "train": len(tr), "swaps": len(pairs), "hits": hits,
           "left_over_per_1000": {k: int(round(1000 * v / max(whole, 1e-12))) for k, v in left.items()}}
    open(out, "a", encoding="utf-8").write(json.dumps(row) + "\n")
    P(json.dumps(row))
P("direction done")
