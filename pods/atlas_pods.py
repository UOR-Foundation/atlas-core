"""Phase 2: a controlled test. Small networks invent a code for 96 objects whose task statistics carry a chosen
table of inner products. Does the table's structure come out in the code, and does the Atlas do this better than a decoy?

An independent, standard signalling game written for this study. Training uses floating point (declared as an
instrument). Every reported number is a whole-number count, or is computed in integers from codes rounded once to
multiples of 1/4096.

Setup, fixed before the sealed run:
- Objects: 96. A condition is a table G of inner products (values -8, -4, 0, 4, 8) over the objects.
- Task: a sender sees an object and emits a message of 8 numbers in [-1, 1]. Noise is added. A receiver reads the
  message and outputs a distribution over the 96 objects. The target distribution for object i is
  q(j | i) proportional to exp(G[i][j] / TAU): confusing i with a similar object costs little.
  So the table enters only through the task statistics, never through the networks.
- A group is 4 senders and 4 receivers trained together with random pairing, so they share one code.
  GROUPS groups per condition, each from its own seed.
- Objects are split once, by a fixed seed, into 58 for fitting maps and 38 held out (19 unused, 19 sealed).
Measures, per group:
- accuracy: how often a receiver's top choice is the object the sender saw (no noise), over all 16 pairings.
- fidelity: squared agreement (linear CKA, squared) between the table and the inner products of the group's mean codes,
  in parts per 1000, by exact integer arithmetic. Reported against the group's own table and the other table.
- transfer: senders of another group of the same condition speak to this group's receivers through a map fitted on
  the 58 fitting objects (centred rotation plus one scale). Hits on the 19 sealed objects, with the unmapped
  messages as the null and this group's own senders as the ceiling. R = 1000 * (S - N) / (C - N).
Usage: atlas_pods.py <atlas-tables.json> <condition: atlas | decoy | tuning> <out.json> [steps]
"""
import json, random, sys
import numpy as np
import torch
import torch.nn as nn
import blake3

tables_path, condition, out = sys.argv[1:4]
STEPS = int(sys.argv[4]) if len(sys.argv) > 4 else 4000
TAU, NOISE, WIDTH, HIDDEN, GROUPS, PODS, BATCH, LR = 2.0, 0.3, 8, 64, 6, 4, 256, 1e-3
N = 96
torch.set_num_threads(4)
T = json.load(open(tables_path, encoding="utf-8"))


def tuning_table():
    """A table that is neither the Atlas nor the decoy, used only to check that training works."""
    rng = random.Random(20261201)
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
    V = np.array(pick + [tuple(-x for x in v) for v in pick], dtype=np.int64)
    return (V @ V.T).tolist()


TABLE = {"atlas": T["atlas"]["inner_products"], "decoy": T["decoy"]["inner_products"]}
if condition == "tuning":
    TABLE["tuning"] = tuning_table()
G = np.array(TABLE[condition], dtype=np.int64)
OFFSET = {"atlas": 1000, "decoy": 2000, "tuning": 3000}[condition]
order = list(range(N))
random.Random(77).shuffle(order)
FIT, SEALED = order[:58], order[77:]


class Sender(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Embedding(N, HIDDEN), nn.ReLU(), nn.Linear(HIDDEN, WIDTH))

    def forward(self, x):
        return torch.tanh(self.net(x))


class Receiver(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(WIDTH, HIDDEN), nn.ReLU(), nn.Linear(HIDDEN, N))

    def forward(self, m):
        return self.net(m)


def train_group(seed):
    torch.manual_seed(seed)
    gen = torch.Generator().manual_seed(seed)
    senders = [Sender() for _ in range(PODS)]
    receivers = [Receiver() for _ in range(PODS)]
    params = [p for m in senders + receivers for p in m.parameters()]
    opt = torch.optim.Adam(params, lr=LR)
    q = torch.softmax(torch.tensor(G, dtype=torch.float32) / TAU, dim=1)
    for _ in range(STEPS):
        s = int(torch.randint(PODS, (1,), generator=gen))
        r = int(torch.randint(PODS, (1,), generator=gen))
        x = torch.randint(N, (BATCH,), generator=gen)
        m = senders[s](x)
        m = m + NOISE * torch.randn(m.shape, generator=gen)
        logp = torch.log_softmax(receivers[r](m), dim=1)
        loss = -(q[x] * logp).sum(1).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
    return senders, receivers


@torch.no_grad()
def messages(sender):
    return sender(torch.arange(N)).numpy().astype(np.float64)


@torch.no_grad()
def hits(receiver, msgs, objects):
    choice = receiver(torch.tensor(msgs[objects], dtype=torch.float32)).argmax(1).numpy()
    return int((choice == np.array(objects)).sum())


def fidelity(codes, table):
    """Squared linear CKA between the inner products of the rounded codes and the table, in parts per 1000. Exact integers."""
    M = np.rint(codes * 4096).astype(np.int64)
    total = M.sum(0)
    M = M - (2 * total + N) // (2 * N)
    K = (M @ M.T).astype(object)
    Tb = np.array(table, dtype=np.int64)
    Tc = (Tb * N * N - Tb.sum(0, keepdims=True) * N - Tb.sum(1, keepdims=True) * N + int(Tb.sum())).astype(object)   # centred, times N*N
    kt = int((K * Tc).sum())
    kk, tt = int((K * K).sum()), int((Tc * Tc).sum())
    return 0 if kt <= 0 else (1000 * kt * kt) // (kk * tt)


def fit_map(A, B):
    """Centred rotation plus one scale taking codes A to codes B, fitted on the fitting objects."""
    muA, muB = A[FIT].mean(0), B[FIT].mean(0)
    X, Y = A[FIT] - muA, B[FIT] - muB
    U, _, Vt = np.linalg.svd(Y.T @ X)
    Q = U @ Vt
    s = np.linalg.norm(Y) / max(np.linalg.norm(X), 1e-12)
    return lambda m: muB + s * (m - muA) @ Q.T


groups = []
for g in range(GROUPS):
    senders, receivers = train_group(OFFSET + g)
    msgs = [messages(s) for s in senders]
    mean = np.mean(msgs, 0)
    groups.append({"senders": senders, "receivers": receivers, "msgs": msgs, "mean": mean})
    print("group %d trained" % g, flush=True)

res = {"condition": condition, "steps": STEPS, "groups": []}
other = "decoy" if condition == "atlas" else "atlas"
for g, grp in enumerate(groups):
    acc = sum(hits(r, m, list(range(N))) for m in grp["msgs"] for r in grp["receivers"])
    S = Nn = C = 0
    for d, don in enumerate(groups):
        if d == g:
            continue
        f = fit_map(don["mean"], grp["mean"])
        for m in don["msgs"]:
            for r in grp["receivers"]:
                S += hits(r, f(m), SEALED)
                Nn += hits(r, m, SEALED)
    for m in grp["msgs"]:
        for r in grp["receivers"]:
            C += hits(r, m, SEALED) * (GROUPS - 1)
    row = {"group": g, "accuracy_hits": acc, "accuracy_trials": PODS * PODS * N,
           "fidelity_own": fidelity(grp["mean"], TABLE[condition]),
           "fidelity_other": fidelity(grp["mean"], TABLE[other]) if condition != "tuning" else None,
           "transfer_hits": S, "null_hits": Nn, "ceiling_hits": C, "transfer_trials": (GROUPS - 1) * PODS * PODS * len(SEALED),
           "R": (1000 * (S - Nn)) // (C - Nn) if C > Nn else None,
           "codes": "blake3:" + blake3.blake3(np.rint(grp["mean"] * 4096).astype(np.int64).tobytes()).hexdigest()}
    res["groups"].append(row)
    print(json.dumps(row), flush=True)
json.dump(res, open(out, "w"), indent=1)
print("wrote", out)
