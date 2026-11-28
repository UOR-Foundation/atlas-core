import sys, json

p, summ = sys.argv[1], json.load(open(sys.argv[2]))
s = open(p, encoding="utf-8").read()
rows = "\n".join(
    "| %s to %s | %s | %.1f%% | %.1f%% | %.1f%% | %.1f%% | %s |" % (
        r["donor"], r["recipient"], ", ".join(str(x) for x in r["test_pairs"]), 100 * r["rotation"],
        r["random_tenths"] / 10, r["shuffled_tenths"] / 10, 100 * r["self_swap"], "pass" if r["passes"] else "fail")
    for r in summ["pairs"])
E1, E2, E4 = summ["E1"], summ["E2"], summ["E4"]
block = """## Results of the run of 2026-11-28, and verdicts

One-paragraph answer. "Every LLM is a projection of the Atlas" is ill-posed as worded, and after this run it is neither supported nor refuted. The formal side is in good shape: the Atlas is one kernel-checked object of 96 cells with E8 symmetries. The empirical side did not reach the question: on the three small models this machine could run, the replication of Plato's Key failed its own gate, so by the rules sealed before the run the Atlas tests are left uninterpreted.

### Replication

Three models (Qwen2.5-1.5B, SmolLM2-1.7B, GPT-2 medium), 2,098 sampled facts, 3 seeds, CPU. Facts recalled on the first-token test: Qwen 513, SmolLM2 547, GPT-2 medium 261.

| Donor to recipient | Test swaps per seed | Rotation | Random rotation | Shuffled rotation | Self-swap ceiling | Pair rule |
| --- | --- | --- | --- | --- | --- | --- |
%s

The pair rule needs rotation above ten times the larger control, and at least half the ceiling. No pair passes, so the gate (two thirds of the pairs) is closed.

![Transfer accuracy by pair](results/transfer.png)

![Transfer against rank](results/rank.png)

Reading it honestly:

- Rotation transfer is real in five of six directions: 21 to 29 percent against controls of 3 to 16 percent. In one direction (Qwen to SmolLM2) it equals its control.
- It is far from the paper. There the controls stay under 2.2 percent; here they reach 16 percent. With 35 to 84 swaps per seed and answer sets as small as a handful of continents or languages, a random patch often produces the donor's answer by chance.
- So the setup, not the Atlas, is what failed: small models, few recalled facts, a first-token test, and small relations. The paper's models are 1.5B to 27B on a GPU with 8,800 facts.

### E1 to E4

These were computed, and by the sealed rules they are not interpreted. They are reported for the record and should not be cited as evidence either way.

- E1. Shared space from %d facts common to all three models: participation ratio %.2f, and %d dimensions hold 90 percent of the variance. That is far below the 128 to 256 the paper needs, and it means the alignment was dominated by a few very large directions. It is a symptom of the weak setup.
- E2. Angle statistics: the mass near 90 degrees is %.2f against a null 99th percentile of %.2f; the masses near 60 and 120 degrees are below their nulls. The cluster gap is largest at k = %d, not at 48 or 96. Had the gate been open, the sealed rule would have returned "refuted" for E2, because the peak is not at 48 or 96.
- E3. Not testable yet. The new unified object makes it closer: it supplies a concrete group of 9,216 symmetries and a 96-point permutation action that is specific to the Atlas. What is still missing is the theory's statement of how that action sits inside a model's representation space.
- E4. BLAKE3 bits of the subject do not predict position: held-out R squared %.2f against a null 95th percentile of %.2f. No signal, as expected of a hash.

![E2 angles](results/angles.png)

### The verdict is computed by Lean's kernel

[Results.lex.tex](prism-init/atlas-claim/app/src/Results.lex.tex) holds only raw integer counts: hits and trials per seed. The kernel computes each rate as an exact fraction, rounds it to tenths of a percent, applies the sealed rules and states the outcome. App total: 73 of 73 theorems, `build`, `verify` and `check` exit 0.

- `pair_0_rates_from_raw_counts` to `pair_5_rates_from_raw_counts`: the six rows of the table above, recomputed by the kernel.
- `the_number_of_passing_pairs`: 0. `the_replication_gate`: closed.
- `the_verdict_on_e2`, `the_verdict_on_e4`, `the_verdict_on_the_atlas_specific_claim`: not interpreted.
- [VerdictProperties.lex.tex](prism-init/atlas-claim/app/src/VerdictProperties.lex.tex): nine theorems that the rules behave sensibly for every input. More transfer, a weaker control or a lower ceiling never fails a passing pair; a pair with no transfer never passes; a failed gate leaves every test uninterpreted.

What the kernel does not cover: the counts themselves. They come from running real models in floating-point PyTorch.

Addresses: results file `blake3:3bfebc24809a20d914bd5ad71e2eea642f6defd4672c6408fac7c74da92172f7`; the experiment script and the rules file still match the labels sealed before the run; holo with all 73 proofs `blake3:297fec79689ea30c8943dc9b550e9f918d9d29b18a0800ea21ff42e4f38d8f62`.

### Verdict per component

| Component | Verdict | Evidence |
| --- | --- | --- |
| The Atlas as one object (byte classes, label graph, E8 instance) | Proved | `Bridge`, `Classes`, `Equivariant`, `E8` modules |
| The two rotations are E8 symmetries; negation is the context half-turn | Proved | `Equivariant` |
| A definition of projection that can fail and that a content address does not meet | Proved, on a toy | `Atlas` module, T2 to T4 |
| Content addresses as positions | Refuted on the toy, and no signal in E4 (uninterpreted) | T3 theorems |
| A lossless one-to-one map from models into the Atlas | Refuted by counting | `Limits` |
| The GPT-3 number match as evidence | Not supported | Matches no better than random sets |
| Plato's Key replication on this machine | Failed its gate | Table above |
| E2 Atlas geometry in the shared space | Not interpreted | Gate closed |
| E3 Atlas symmetry constraint | Not testable yet | Representation not specified |
| "Every LLM is a projection of the Atlas" | Ill-posed as worded; untested in its sharp form | This report |

Strongest claim the evidence supports, in one sentence: the Atlas is a single, exactly specified, kernel-checked finite object on which its own transforms act as E8 symmetries, and whether any language model's representations carry that structure is still unmeasured.

The next experiment that would most change the verdict: the same sealed pipeline on the paper's scale, meaning three models of 7B to 9B on a GPU with the full fact set, so the gate can open; and, with TF1 in hand, E3 using the 9,216-element symmetry group that now exists as an object.

"""
block = block % (rows, E1["facts"], E1["participation_ratio"], E1["dims_for_90pct_variance"],
                 E2["angles"]["90"]["observed"], E2["angles"]["90"]["null_p99"], E2["gap_argmax_k"],
                 E4["r2_observed_mean"], E4["r2_null_p95"])
a = "## Sources: claimed, defined, proved"
assert a in s
s = s.replace(a, block + a, 1)
i = s.index("Status:")
j = s.index("\n", i)
s = s[:i] + "Status: complete for this machine. 73 theorems kernel-proved. The experiment on real LLMs ran and failed its replication gate, so the Atlas tests are uninterpreted. No verdict on real LLMs." + s[j:]
s = s.replace("## E1 to E4: running, no results yet", "## E1 to E4: how the run was set up")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
