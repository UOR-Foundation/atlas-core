"""Phase 4: Plato's Key replication plus the Atlas tests E1, E2, E4.

Protocol (from the Plato's Key page, 2026-11-25): keys are hidden states at the last
subject token, at 22 to 38 percent of depth; the map is a centered Procrustes rotation
plus one scale, fit on training subjects, layers chosen on validation subjects, results
on test subjects; controls are a random rotation and a rotation fit on shuffled pairs.

Stated deviations from the paper:
  - "generates the answer" is judged on the first answer token only;
  - the paper's 8,800 facts are not published, so facts come from --facts (JSONL rows
    {"subject", "prompt", "answer", "relation"}; the prompt contains the subject and
    stops before the answer);
  - chaining and dark-memory experiments are not included.

E3 is not run here. See REPORT.md: for copies of the 8-dimensional representation the
set of commuting maps is the same for every irreducible group, so the test cannot
separate the Atlas from a null until the theory names a representation.

Usage:
  python platos_key.py --models Qwen/Qwen2.5-7B meta-llama/Llama-3.1-8B google/gemma-2-9b \
      --facts facts.jsonl --out results
  python platos_key.py --smoke --models <tiny model> <tiny model> --out smoke   (mechanics only)
"""
import argparse, json, math, os, random, hashlib, itertools
import numpy as np
import torch

p = argparse.ArgumentParser()
p.add_argument("--models", nargs="+", required=True)
p.add_argument("--facts")
p.add_argument("--out", required=True)
p.add_argument("--smoke", action="store_true")
p.add_argument("--seeds", type=int, default=5)
p.add_argument("--max-eval", type=int, default=400, help="facts per accuracy estimate")
p.add_argument("--max-val", type=int, default=150)
p.add_argument("--layer-step", type=int, default=1)
p.add_argument("--k", type=int, default=256, help="components per model for the shared space")
p.add_argument("--nulls", type=int, default=200)
p.add_argument("--per-relation", type=int, default=0, help="cap on facts per relation, 0 = all")
p.add_argument("--threads", type=int, default=0)
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
DEV = "cuda" if torch.cuda.is_available() else "cpu"
if args.threads:
    torch.set_num_threads(args.threads)


# ---------------------------------------------------------------- facts
def load_facts():
    if args.smoke:
        rng = random.Random(0)
        subs = ["Alder", "Birch", "Cedar", "Dogwood", "Elm", "Fir", "Ginkgo", "Hazel", "Ivy", "Juniper",
                "Kapok", "Larch", "Maple", "Nutmeg", "Oak", "Pine", "Quince", "Rowan", "Spruce", "Teak",
                "Upas", "Vine", "Walnut", "Xylosma", "Yew", "Zelkova", "Acacia", "Bamboo", "Cypress", "Date"]
        rows = []
        for rel, tpl in (("r1", "The colour of {} is"), ("r2", "The home of {} is")):
            for s in subs:
                rows.append({"subject": s, "prompt": tpl.format(s), "answer": rng.choice(["red", "blue", "green", "north", "south"]), "relation": rel})
        return rows
    rows = [json.loads(l) for l in open(args.facts, encoding="utf-8") if l.strip()]
    for r in rows:
        assert r["subject"] in r["prompt"], r
    if args.per_relation:
        rng = random.Random(0)
        by = {}
        for r in rows:
            by.setdefault(r["relation"], []).append(r)
        rows = [r for rel in sorted(by) for r in rng.sample(by[rel], min(args.per_relation, len(by[rel])))]
    return rows


# ---------------------------------------------------------------- models
class LM:
    def __init__(self, name):
        from transformers import AutoTokenizer, AutoModelForCausalLM
        self.name = name
        self.tok = AutoTokenizer.from_pretrained(name, local_files_only=args.smoke)
        self.model = AutoModelForCausalLM.from_pretrained(
            name, local_files_only=args.smoke,
            torch_dtype=torch.float16 if DEV == "cuda" else torch.float32).to(DEV).eval()
        m = self.model
        self.blocks = (m.model.layers if hasattr(m, "model") and hasattr(m.model, "layers")
                       else m.transformer.h)
        self.L = len(self.blocks)
        lo, hi = math.ceil(0.22 * self.L), math.floor(0.38 * self.L)
        self.layers = list(range(max(1, lo), max(lo, hi) + 1, args.layer_step)) or [max(1, lo)]

    def encode(self, prompt, subject):
        enc = self.tok(prompt, return_offsets_mapping=True, return_tensors="pt")
        end = prompt.rfind(subject) + len(subject)
        offs = enc.pop("offset_mapping")[0].tolist()
        pos = max(i for i, (a, b) in enumerate(offs) if b <= end and b > a)
        return {k: v.to(DEV) for k, v in enc.items()}, pos

    def first_answer_token(self, answer):
        ids = self.tok(" " + answer, add_special_tokens=False)["input_ids"]
        return ids[0]

    @torch.no_grad()
    def run(self, prompt, subject, patch=None):
        """Return (keys by layer at the subject token, argmax next token).
        patch = (layer, vector): replace the subject-token state leaving block `layer`."""
        enc, pos = self.encode(prompt, subject)
        handle = None
        if patch is not None:
            layer, vec = patch
            v = torch.as_tensor(vec, dtype=self.model.dtype, device=DEV)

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
        keys = None
        if patch is None:
            keys = {l: out.hidden_states[l][0, pos].float().cpu().numpy() for l in self.layers}
        return keys, nxt


# ---------------------------------------------------------------- maps
def procrustes(ZA, ZB):
    """Rows are facts. Returns (muA, muB, R, s) with zB ~ muB + s * (zA - muA) @ R.T"""
    muA, muB = ZA.mean(0), ZB.mean(0)
    A, B = ZA - muA, ZB - muB
    U, _, Vt = np.linalg.svd(B.T @ A, full_matrices=False)
    R = U @ Vt
    s = np.linalg.norm(B) / max(np.linalg.norm(A), 1e-12)
    return muA, muB, R, s


def random_semi_orthogonal(dB, dA, rng):
    q, _ = np.linalg.qr(rng.standard_normal((max(dA, dB), max(dA, dB))))
    return q[:dB, :dA]


def boot_ci(x, rng, n=2000):
    x = np.asarray(x, float)
    if len(x) == 0:
        return [float("nan")] * 3
    m = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return [float(x.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))]


# ---------------------------------------------------------------- main
facts = load_facts()
print(f"{len(facts)} facts, device {DEV}")
K, REC, DIM, LAYERS = {}, {}, {}, {}
lms = {}
for name in dict.fromkeys(args.models):
    lm = LM(name)
    lms[name] = lm
    keys = {l: [] for l in lm.layers}
    rec = []
    for fi, f in enumerate(facts):
        if fi % 500 == 0:
            print(f"  {name}: {fi}/{len(facts)}", flush=True)
        k, nxt = lm.run(f["prompt"], f["subject"])
        for l in lm.layers:
            keys[l].append(k[l])
        rec.append(args.smoke or nxt == lm.first_answer_token(f["answer"]))
    K[name] = {l: np.stack(v) for l, v in keys.items()}
    REC[name] = np.array(rec)
    LAYERS[name] = lm.layers
    DIM[name] = K[name][lm.layers[0]].shape[1]
    print(f"{name}: {lm.L} blocks, key layers {lm.layers}, width {DIM[name]}, recalls {int(REC[name].sum())}/{len(facts)}")

subjects = sorted({f["subject"] for f in facts})
results = {"pairs": [], "config": vars(args), "recall": {n: int(REC[n].sum()) for n in REC}}


def partners(idx, rng):
    """For each fact, another fact of the same relation with a different subject and answer."""
    out = []
    for i in idx:
        c = [j for j in idx if facts[j]["relation"] == facts[i]["relation"]
             and facts[j]["subject"] != facts[i]["subject"] and facts[j]["answer"] != facts[i]["answer"]]
        if c:
            out.append((i, c[rng.integers(len(c))]))
    return out


def transfer(A, B, lA, lB, mapper, prs):
    """Share of swaps where recipient B, on the partner prompt, produces the donor fact's answer."""
    hits = []
    for i, j in prs:
        vec = mapper(K[A][lA][i]) if mapper else K[B][lB][i]
        _, nxt = lms[B].run(facts[j]["prompt"], facts[j]["subject"], patch=(lB, vec))
        hits.append(nxt == lms[B].first_answer_token(facts[i]["answer"]))
    return hits


for seed in range(args.seeds):
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(subjects))
    cut1, cut2 = int(0.6 * len(subjects)), int(0.8 * len(subjects))
    part = {subjects[s]: ("train" if r < cut1 else "val" if r < cut2 else "test") for r, s in enumerate(order)}
    for A, B in itertools.permutations(lms, 2):
        both = [i for i in range(len(facts)) if REC[A][i] and REC[B][i]]
        tr = [i for i in both if part[facts[i]["subject"]] == "train"]
        va = [i for i in both if part[facts[i]["subject"]] == "val"]
        te = [i for i in both if part[facts[i]["subject"]] == "test"]
        if len(tr) < 20 or len(te) < 5:
            print(f"skip {A}->{B} seed {seed}: train {len(tr)} test {len(te)}")
            continue
        va_pairs = partners(va, rng)[: args.max_val]
        best = None
        for lA in LAYERS[A]:
            for lB in LAYERS[B]:
                muA, muB, R, s = procrustes(K[A][lA][tr], K[B][lB][tr])
                acc = np.mean(transfer(A, B, lA, lB, lambda z: muB + s * (z - muA) @ R.T, va_pairs)) if va_pairs else 0.0
                if best is None or acc > best[0]:
                    best = (acc, lA, lB)
        _, lA, lB = best
        muA, muB, R, s = procrustes(K[A][lA][tr], K[B][lB][tr])
        te_pairs = partners(te, rng)[: args.max_eval]
        rot = transfer(A, B, lA, lB, lambda z: muB + s * (z - muA) @ R.T, te_pairs)
        ceil = transfer(A, B, lA, lB, None, te_pairs)
        Rr = random_semi_orthogonal(DIM[B], DIM[A], rng)
        rnd = transfer(A, B, lA, lB, lambda z: muB + s * (z - muA) @ Rr.T, te_pairs)
        perm = rng.permutation(len(tr))
        _, _, Rs, ss = procrustes(K[A][lA][tr], K[B][lB][np.array(tr)[perm]])
        shf = transfer(A, B, lA, lB, lambda z: muB + ss * (z - muA) @ Rs.T, te_pairs)
        # rank sweep: fit in the top-k principal subspaces, rest of the recipient at its mean
        ranks = {}
        for k in (16, 32, 64, 128, 256, 512, 1024):
            if k > min(DIM[A], DIM[B], len(tr) - 1):
                continue
            Ac, Bc = K[A][lA][tr] - muA, K[B][lB][tr] - muB
            VA = np.linalg.svd(Ac, full_matrices=False)[2][:k]
            VB = np.linalg.svd(Bc, full_matrices=False)[2][:k]
            _, _, Rk, sk = procrustes(Ac @ VA.T, Bc @ VB.T)
            ranks[k] = float(np.mean(transfer(
                A, B, lA, lB, lambda z: muB + sk * (((z - muA) @ VA.T) @ Rk.T) @ VB, te_pairs[: args.max_val])))
        row = {"seed": seed, "donor": A, "recipient": B, "layer_donor": lA, "layer_recipient": lB,
               "n_train": len(tr), "n_test_pairs": len(te_pairs),
               "rotation": boot_ci(rot, rng), "self_swap": boot_ci(ceil, rng),
               "random_rotation": boot_ci(rnd, rng), "shuffled_rotation": boot_ci(shf, rng), "rank": ranks}
        results["pairs"].append(row)
        print(json.dumps(row))

# ---------------------------------------------------------------- E1: shared space
names = list(lms)
common, seen_subjects = [], set()
for i in range(len(facts)):  # one fact per subject, so repeats of a subject cannot fake clusters or leak into E4
    if all(REC[n][i] for n in names) and facts[i]["subject"] not in seen_subjects:
        seen_subjects.add(facts[i]["subject"])
        common.append(i)
sel = {}
for n in names:  # each model's most often selected layer, as donor
    ls = [r["layer_donor"] for r in results["pairs"] if r["donor"] == n]
    sel[n] = max(set(ls), key=ls.count) if ls else LAYERS[n][0]
k = min(args.k, len(common) - 1, *[DIM[n] for n in names])
X = []
for n in names:
    Z = K[n][sel[n]][common]
    Z = Z - Z.mean(0)
    U, S, _ = np.linalg.svd(Z, full_matrices=False)
    Z = U[:, :k] * S[:k]
    X.append(Z / np.linalg.norm(Z))
Y = X[0].copy()
for _ in range(50):  # generalized Procrustes
    Xr = []
    for Z in X:
        U, _, Vt = np.linalg.svd(Z.T @ Y, full_matrices=False)
        Xr.append(Z @ (U @ Vt))
    Ynew = np.mean(Xr, 0)
    done = np.linalg.norm(Ynew - Y) < 1e-10
    Y = Ynew
    if done:
        break
ev = np.linalg.svd(Y - Y.mean(0), compute_uv=False) ** 2
results["E1"] = {"facts": len(common), "components": int(k), "layers": sel,
                 "participation_ratio": float(ev.sum() ** 2 / (ev ** 2).sum()),
                 "dims_for_90pct_variance": int(np.searchsorted(np.cumsum(ev) / ev.sum(), 0.9) + 1)}
print("E1", results["E1"])

# ---------------------------------------------------------------- E2: Atlas geometry against a spectrum-matched null
rng = np.random.default_rng(1234)
Yc = Y - Y.mean(0)


def angle_stats(P, rng):
    D = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-12)
    n = len(D)
    a = rng.integers(0, n, 200000)
    b = rng.integers(0, n, 200000)
    keep = a != b
    ang = np.degrees(np.arccos(np.clip((D[a[keep]] * D[b[keep]]).sum(1), -1, 1)))
    return {t: float(np.mean(np.abs(ang - t) <= 5)) for t in (60, 90, 120)}


def kmeans_inertia(D, kk, rng, restarts=3, iters=30):
    best = np.inf
    for _ in range(restarts):
        C = D[rng.choice(len(D), kk, replace=False)].copy()
        for _ in range(iters):
            d2 = (D ** 2).sum(1)[:, None] - 2 * D @ C.T + (C ** 2).sum(1)[None]
            lab = d2.argmin(1)
            for c in range(kk):
                m = lab == c
                if m.any():
                    C[c] = D[m].mean(0)
        d2 = (D ** 2).sum(1)[:, None] - 2 * D @ C.T + (C ** 2).sum(1)[None]
        best = min(best, float(np.maximum(d2.min(1), 0).sum()))
    return best


def kmeans_logw(P, ks, rng):
    D = P / np.maximum(np.linalg.norm(P, axis=1, keepdims=True), 1e-12)
    return {kk: float(np.log(kmeans_inertia(D, kk, rng) + 1e-12)) for kk in ks if kk < len(D)}


def null_cloud(rng):
    """Gaussian cloud with the same size, dimension and covariance spectrum, random basis."""
    G = rng.standard_normal(Yc.shape)
    G = np.linalg.qr(G)[0] if G.shape[0] >= G.shape[1] else G
    return (G[:, : len(ev)] * np.sqrt(ev[: G.shape[1]])) @ random_semi_orthogonal(Yc.shape[1], Yc.shape[1], rng)


ks = (8, 16, 24, 32, 48, 64, 96, 128, 192)
obs_a, obs_k = angle_stats(Yc, rng), kmeans_logw(Yc, ks, rng)
null_a, null_k = [], []
for t in range(args.nulls):
    N = null_cloud(rng)
    null_a.append(angle_stats(N, rng))
    if t < max(10, args.nulls // 10):
        null_k.append(kmeans_logw(N, ks, rng))
E2 = {"angles": {}, "gap": {}}
for t in (60, 90, 120):
    v = np.array([d[t] for d in null_a])
    E2["angles"][t] = {"observed": obs_a[t], "null_mean": float(v.mean()), "null_p99": float(np.quantile(v, 0.99)),
                       "beats_p99": bool(obs_a[t] > np.quantile(v, 0.99))}
for kk in obs_k:
    v = np.array([d[kk] for d in null_k])
    E2["gap"][kk] = {"gap": float(v.mean() - obs_k[kk]), "null_sd": float(v.std())}
if E2["gap"]:
    E2["gap_argmax_k"] = int(max(E2["gap"], key=lambda q: E2["gap"][q]["gap"]))
    E2["supported"] = bool(any(a["beats_p99"] for a in E2["angles"].values()) and E2["gap_argmax_k"] in (48, 96))
results["E2"] = E2
print("E2", json.dumps(E2))

# ---------------------------------------------------------------- E4: content addresses
try:
    import blake3
    digest = lambda b: blake3.blake3(b).digest()
    hname = "blake3"
except ImportError:  # recorded in the output; install blake3 for the stated test
    digest = lambda b: hashlib.sha256(b).digest()
    hname = "sha256 (blake3 not installed)"
H = np.array([np.unpackbits(np.frombuffer(digest(facts[i]["subject"].encode()), dtype=np.uint8))[:64] for i in common], float)
T = Yc[:, : min(16, Yc.shape[1])]


def heldout_r2(H, T, rng):
    idx = rng.permutation(len(H))
    c = int(0.7 * len(H))
    a, b = idx[:c], idx[c:]
    Hm, Tm = H[a].mean(0), T[a].mean(0)
    W = np.linalg.solve((H[a] - Hm).T @ (H[a] - Hm) + 10.0 * np.eye(H.shape[1]), (H[a] - Hm).T @ (T[a] - Tm))
    pred = (H[b] - Hm) @ W + Tm
    return float(1 - ((T[b] - pred) ** 2).sum() / max(((T[b] - Tm) ** 2).sum(), 1e-12))


obs = [heldout_r2(H, T, rng) for _ in range(50)]
nul = [heldout_r2(H[rng.permutation(len(H))], T, rng) for _ in range(500)]
results["E4"] = {"hash": hname, "r2_observed_mean": float(np.mean(obs)), "r2_null_mean": float(np.mean(nul)),
                 "r2_null_p95": float(np.quantile(nul, 0.95)), "signal": bool(np.mean(obs) > np.quantile(nul, 0.95))}
print("E4", results["E4"])

results["E3"] = "not run: the representation of the Atlas group on the shared space is unspecified (see REPORT.md)"
json.dump(results, open(os.path.join(args.out, "results.json"), "w"), indent=1, default=str)
np.save(os.path.join(args.out, "shared_space.npy"), Y)
print("wrote", os.path.join(args.out, "results.json"))
