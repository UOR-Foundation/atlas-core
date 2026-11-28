"""Turn the experiment's results.json into (1) a summary, (2) plots, and (3) a LexLean module
that feeds the measured numbers to the sealed verdict rules, so the verdict is computed by
Lean's kernel and not by hand.

Aggregation, fixed here before the full results were read: for each directed pair, each quantity
is its mean over seeds; the control is the larger of the random-rotation and shuffled-rotation
controls. The LexLean module receives only raw integer counts (hits and trials per seed). The
kernel itself computes each mean as an exact fraction, rounds it to tenths of a percent (half up),
and applies the sealed rules. This script computes the same numbers independently and the module
states them as theorems, so a disagreement makes the check fail.
Usage: finalize.py <results.json> <out dir for plots and summary> <out Results.lex.tex>
"""
import sys, json, os, collections
import numpy as np

res_path, out_dir, lex_path = sys.argv[1:4]
os.makedirs(out_dir, exist_ok=True)
R = json.load(open(res_path))
short = lambda n: n.split("/")[-1]
pairs = collections.defaultdict(list)
for r in R["pairs"]:
    pairs[(short(r["donor"]), short(r["recipient"]))].append(r)
rows, passing = [], 0
def counts(rs, key):
    out = []
    for x in rs:
        n = x["n_test_pairs"]
        h = round(x[key][0] * n)
        assert abs(x[key][0] * n - h) < 1e-6, (key, x[key][0], n)
        out.append((h, n))
    return out


def frac(cs):
    """Mean over seeds of hits/n as an exact fraction num/den."""
    den = len(cs)
    for _, n in cs:
        den *= n
    num = 0
    for i, (h, _) in enumerate(cs):
        t = h
        for j, (_, n) in enumerate(cs):
            if j != i:
                t *= n
        num += t
    return num, den


tenths = lambda num, den: (2000 * num + den) // (2 * den)  # tenths of a percent, rounded half up
for (a, b), rs in sorted(pairs.items()):
    C = {k: counts(rs, k) for k in ("rotation", "self_swap", "random_rotation", "shuffled_rotation")}
    F = {k: frac(v) for k, v in C.items()}
    T = {k: tenths(*v) for k, v in F.items()}
    rot_t, ceil_t = T["rotation"], T["self_swap"]
    ctl_t = max(T["random_rotation"], T["shuffled_rotation"])
    ok = (10 * ctl_t < rot_t) and (ceil_t <= 2 * rot_t)
    passing += ok
    rows.append({"donor": a, "recipient": b, "seeds": len(rs), "test_pairs": [x["n_test_pairs"] for x in rs],
                 "counts": C, "fractions": F,
                 "rotation": rot_t / 1000, "control": ctl_t / 1000, "self_swap": ceil_t / 1000, "rotation_tenths": rot_t,
                 "random_tenths": T["random_rotation"], "shuffled_tenths": T["shuffled_rotation"],
                 "control_tenths": ctl_t, "ceiling_tenths": ceil_t, "passes": bool(ok),
                 "rotation_by_seed": [x["rotation"] for x in rs],
                 "rank": {k: float(np.mean([x["rank"][k] for x in rs if k in x["rank"]])) for k in sorted({k for x in rs for k in x["rank"]}, key=int)}})
n_pairs = len(rows)
gate = 1 if (n_pairs >= 1 and 2 * n_pairs <= 3 * passing) else 0
E2 = R.get("E2", {})
angles_beating = sum(1 for v in E2.get("angles", {}).values() if v.get("beats_p99"))
gap_peak = int(E2.get("gap_argmax_k", 0))
E4 = R.get("E4", {})
off = lambda x: int(round((float(x) + 10.0) * 1000))  # R squared can be negative: shift by 10
e4_obs, e4_p95 = off(E4.get("r2_observed_mean", -10)), off(E4.get("r2_null_p95", -10))
names = {0: "supported", 1: "refuted", 2: "not testable yet", 3: "not interpreted"}
e2v = 3 if gate == 0 else (0 if (angles_beating >= 1 and gap_peak in (48, 96)) else 1)
e4v = 3 if gate == 0 else (0 if e4_p95 < e4_obs else 1)
atl = 3 if gate == 0 else (1 if e2v == 1 else (0 if e2v == 0 and False else 2))
summary = {"pairs": rows, "passing_pairs": passing, "directed_pairs": n_pairs, "gate": gate,
           "E1": R.get("E1"), "E2": E2, "E4": E4, "angles_beating": angles_beating, "gap_peak": gap_peak,
           "verdicts": {"E2": names[e2v], "E3": names[2], "E4": names[e4v], "atlas_specific_claim": names[atl]},
           "recall": R.get("recall")}
json.dump(summary, open(os.path.join(out_dir, "summary.json"), "w"), indent=1)
for r in rows:
    print("%-14s -> %-14s rotation %5.1f%%  control %5.1f%%  self-swap %5.1f%%  %s" % (
        r["donor"], r["recipient"], 100 * r["rotation"], 100 * r["control"], 100 * r["self_swap"], "PASS" if r["passes"] else "fail"))
print("passing", passing, "of", n_pairs, "-> gate", gate)
print("E1", R.get("E1"))
print("E2 angles beating p99:", angles_beating, "gap peak k:", gap_peak, "| E4", E4)
print("verdicts", summary["verdicts"])

# ---- plots
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(9, 4))
x = np.arange(n_pairs)
ax.bar(x - 0.27, [100 * r["self_swap"] for r in rows], 0.27, label="self-swap ceiling", color="#bbbbbb")
ax.bar(x, [100 * r["rotation"] for r in rows], 0.27, label="rotation", color="#1f5fa8")
ax.bar(x + 0.27, [100 * r["control"] for r in rows], 0.27, label="best control", color="#c0504d")
for i, r in enumerate(rows):
    lo = 100 * min(s[1] for s in r["rotation_by_seed"])
    hi = 100 * max(s[2] for s in r["rotation_by_seed"])
    ax.plot([i, i], [lo, hi], color="black", lw=1)
ax.set_xticks(x)
ax.set_xticklabels(["%s\n-> %s" % (r["donor"], r["recipient"]) for r in rows], fontsize=7)
ax.set_ylabel("swaps that produce the donor's answer (%)")
ax.set_title("Transfer accuracy by directed pair (mean over seeds; line = widest 95% interval)")
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(out_dir, "transfer.png"), dpi=130)

fig, ax = plt.subplots(figsize=(6, 3.6))
for r in rows:
    ks = sorted(r["rank"], key=int)
    ax.plot([int(k) for k in ks], [100 * r["rank"][k] for k in ks], marker="o", ms=3, lw=1, label="%s -> %s" % (r["donor"], r["recipient"]))
ax.set_xscale("log", base=2)
ax.set_xlabel("principal components kept")
ax.set_ylabel("transfer accuracy (%)")
ax.set_title("Transfer against rank")
ax.legend(fontsize=6)
fig.tight_layout()
fig.savefig(os.path.join(out_dir, "rank.png"), dpi=130)

if E2.get("angles"):
    fig, ax = plt.subplots(figsize=(5, 3.4))
    ts = sorted(E2["angles"], key=int)
    xx = np.arange(len(ts))
    ax.bar(xx - 0.2, [E2["angles"][t]["observed"] for t in ts], 0.4, label="shared space", color="#1f5fa8")
    ax.bar(xx + 0.2, [E2["angles"][t]["null_p99"] for t in ts], 0.4, label="null, 99th percentile", color="#bbbbbb")
    ax.set_xticks(xx)
    ax.set_xticklabels(["%s deg" % t for t in ts])
    ax.set_ylabel("share of pairs within 5 degrees")
    ax.set_title("E2: root angles against the null")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "angles.png"), dpi=130)

# ---- the kernel-computed verdict
BS = chr(92)


def thm(name, statement):
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: %s,\n  proof: decide{},\n  axioms: []\n}" % (name, statement))


d, t = [], []
count_terms = []
d.append("definition{name: tenths, parameters: [num : Nat, den : Nat], result: Nat, body: (prim quotient ((prim multiply 2000 num : Nat) + den) (prim multiply 2 den : Nat) 0 : Nat)}")
d.append("definition{name: larger, parameters: [x : Nat, y : Nat], result: Nat, body: (if (x <? y) then y else x)}")


def prod(xs):
    e = str(xs[0])
    for x in xs[1:]:
        e = f"(prim multiply {e} {x} : Nat)"
    return e


def num_expr(cs):
    terms = [prod([h] + [n for j, (_, n) in enumerate(cs) if j != i]) for i, (h, _) in enumerate(cs)]
    e = terms[0]
    for x in terms[1:]:
        e = f"({e} + {x})"
    return e


def den_expr(cs):
    return prod([len(cs)] + [n for _, n in cs])


for i, r in enumerate(rows):
    for key, nm in (("rotation", "rotation"), ("self_swap", "ceiling"), ("random_rotation", "random"), ("shuffled_rotation", "shuffled")):
        cs = r["counts"][key]
        d.append("definition{name: %s%d, parameters: [], result: Nat, body: (tenths %s %s)}" % (nm, i, num_expr(cs), den_expr(cs)))
    d.append("definition{name: control%d, parameters: [], result: Nat, body: (larger (random%d) (shuffled%d))}" % (i, i, i))
    d.append("definition{name: pair%d, parameters: [], result: Bool, body: (Verdict::pairPasses (rotation%d) (control%d) (ceiling%d))}" % (i, i, i, i))
    t.append(thm("pair_%d_rates_from_raw_counts" % i, "(((((rotation%d) =? %d) && ((control%d) =? %d)) && ((ceiling%d) =? %d)) = true)"
                 % (i, r["rotation_tenths"], i, r["control_tenths"], i, r["ceiling_tenths"])))
    count_terms.append("(if (pair%d) then 1 else 0)" % i)
expr = count_terms[0]
for c in count_terms[1:]:
    expr = f"({expr} + {c})"
d.append("definition{name: passingPairs, parameters: [], result: Nat, body: %s}" % expr)
d.append("definition{name: gate, parameters: [], result: Nat, body: (Verdict::gatePasses (passingPairs) %d)}" % n_pairs)
d.append("definition{name: e2, parameters: [], result: Nat, body: (Verdict::e2Verdict (gate) %d %d)}" % (angles_beating, gap_peak))
d.append("definition{name: e4, parameters: [], result: Nat, body: (Verdict::e4Verdict (gate) %d %d)}" % (e4_obs, e4_p95))
d.append("definition{name: atlasClaim, parameters: [], result: Nat, body: (Verdict::atlasVerdict (gate) (e2) (Verdict::e3Verdict))}")
t.append(thm("the_number_of_passing_pairs", "((passingPairs) = %d)" % passing))
t.append(thm("the_replication_gate", "((gate) = %d)" % gate))
t.append(thm("the_verdict_on_e2", "((e2) = %d)" % e2v))
t.append(thm("the_verdict_on_e4", "((e4) = %d)" % e4v))
t.append(thm("the_verdict_on_the_atlas_specific_claim", "((atlasClaim) = %d)" % atl))
head = [BS + "begin{lexlean}{Results}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{Verdict}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(lex_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", lex_path, "| codes: 0 supported, 1 refuted, 2 not testable yet, 3 not interpreted")
