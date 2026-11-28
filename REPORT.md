# "Every LLM is a projection of the UOR Atlas": report, 2026-11-28

Status: complete for this machine. 73 theorems kernel-proved. The experiment on real LLMs ran and failed its replication gate, so the Atlas tests are uninterpreted. No verdict on real LLMs.

## Results of the run of 2026-11-28, and verdicts

One-paragraph answer. "Every LLM is a projection of the Atlas" is ill-posed as worded, and after this run it is neither supported nor refuted. The formal side is in good shape: the Atlas is one kernel-checked object of 96 cells with E8 symmetries. The empirical side did not reach the question: on the three small models this machine could run, the replication of Plato's Key failed its own gate, so by the rules sealed before the run the Atlas tests are left uninterpreted.

### Replication

Three models (Qwen2.5-1.5B, SmolLM2-1.7B, GPT-2 medium), 2,098 sampled facts, 3 seeds, CPU. Facts recalled on the first-token test: Qwen 513, SmolLM2 547, GPT-2 medium 261.

| Donor to recipient | Test swaps per seed | Rotation | Random rotation | Shuffled rotation | Self-swap ceiling | Pair rule |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen2.5-1.5B to SmolLM2-1.7B | 84, 75, 66 | 8.3% | 8.5% | 7.2% | 57.4% | fail |
| Qwen2.5-1.5B to gpt2-medium | 41, 35, 38 | 28.1% | 2.8% | 3.6% | 45.8% | fail |
| SmolLM2-1.7B to Qwen2.5-1.5B | 84, 75, 66 | 22.8% | 13.0% | 9.0% | 65.0% | fail |
| SmolLM2-1.7B to gpt2-medium | 40, 36, 35 | 21.5% | 2.6% | 5.4% | 56.1% | fail |
| gpt2-medium to Qwen2.5-1.5B | 41, 35, 38 | 26.4% | 16.4% | 11.3% | 59.0% | fail |
| gpt2-medium to SmolLM2-1.7B | 40, 36, 35 | 29.1% | 13.6% | 14.5% | 68.6% | fail |

The pair rule needs rotation above ten times the larger control, and at least half the ceiling. No pair passes, so the gate (two thirds of the pairs) is closed.

![Transfer accuracy by pair](results/transfer.png)

![Transfer against rank](results/rank.png)

Reading it honestly:

- Rotation transfer is real in five of six directions: 21 to 29 percent against controls of 3 to 16 percent. In one direction (Qwen to SmolLM2) it equals its control.
- It is far from the paper. There the controls stay under 2.2 percent; here they reach 16 percent. With 35 to 84 swaps per seed and answer sets as small as a handful of continents or languages, a random patch often produces the donor's answer by chance.
- So the setup, not the Atlas, is what failed: small models, few recalled facts, a first-token test, and small relations. The paper's models are 1.5B to 27B on a GPU with 8,800 facts.

### E1 to E4

These were computed, and by the sealed rules they are not interpreted. They are reported for the record and should not be cited as evidence either way.

- E1. Shared space from 162 facts common to all three models: participation ratio 1.39, and 3 dimensions hold 90 percent of the variance. That is far below the 128 to 256 the paper needs, and it means the alignment was dominated by a few very large directions. It is a symptom of the weak setup.
- E2. Angle statistics: the mass near 90 degrees is 0.57 against a null 99th percentile of 0.10; the masses near 60 and 120 degrees are below their nulls. The cluster gap is largest at k = 8, not at 48 or 96. Had the gate been open, the sealed rule would have returned "refuted" for E2, because the peak is not at 48 or 96.
- E3. Not testable yet. The new unified object makes it closer: it supplies a concrete group of 9,216 symmetries and a 96-point permutation action that is specific to the Atlas. What is still missing is the theory's statement of how that action sits inside a model's representation space.
- E4. BLAKE3 bits of the subject do not predict position: held-out R squared -3.17 against a null 95th percentile of 0.01. No signal, as expected of a hash.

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

## Sources: claimed, defined, proved

"Proved in this run" means Lean's kernel accepted it during this session.

| Source | Claimed | Defined | Proved in this run |
| --- | --- | --- | --- |
| `UOR-Foundation/atlas-12288` (commit `aef42a6`, 2025-10-03) | 3/8 compression bound, unity constraint, isomorphism Phi (README) | Pages 48, Bytes 256, R96, a Core structure, in 11 Lean files, 747 lines | Nothing. A search for `theorem`, `lemma`, `axiom`, `example`, `sorry` over every `.lean` file returns no match. |
| `UOR-Foundation/lexlean` `examples/uor-atlas` (commit `8d3ab0a`, 2026-11-26) | The E8 Atlas proof graph, 86 modules | 5,615 declarations: 3,683 theorems, 1,087 definitions | Not re-verified here. The repo's own audit record lists each with axioms `propext, Classical.choice, Quot.sound`. See blockers. |
| `afflom/atlas-explorer` | 29 theorem names cited | Page only, no proofs | All 29 names exist as theorems in `uor-atlas`. None re-verified here. |
| `Hologram-Technologies/prism-hologram-ai` | Checks model files | Cloned | Not audited yet. |
| `npx prism-code@latest init` | One command starts an app | Wrote 58 template files, version 0.11.8 | `check`, `build`, `verify` all exit 0 on the scaffold. |

Statements read from the kernel terms of `uor-atlas` (rendered by `work/scripts/show.py`):

- `Roots.T5`: the 240 E8 roots are enumerated exactly, without repeats.
- `Roots.T8`: the 120 root classes form a strongly regular graph (120, 56, 28, 24).
- `Blocks.T12`, `Blocks.T13`: an Atlas instance has 48 classes and 96 roots.
- `Census.T22`, `Closure.T23`, `Closure.T24`: exactly 3,150 blocks, 1,575 frames, 75,600 Atlas instances.
- `Group.T59`: the symmetry group has order 348,364,800, which is |W(E8)| / 2.
- `Parameters.T4`: `D8 = D6 * D7`, that is 12288 = 96 * 128.

Two corrections to the brief's leads:

- The explorer does reference 12288, once, as "48 instance classes x 256 (T4)". The two Atlases are not wholly unconnected.
- The connection is arithmetic only. `Parameters.D8` appears in no module except `Parameters`. No theorem gives 12288 any structure.

The explorer page never mentions LLMs, neural networks or transformers.

## Which Atlas

The E8 Atlas: 48 of the 120 root classes of E8, in 4 blocks of 12.
It is the only one with theorems behind it.
The 12288 object is, on current evidence, a product of two Atlas counts with no proved structure and no proved map to the E8 object.
The claim should not use 12288 as a space until someone states and proves what its 12,288 coordinates are.

The E8 Atlas lives in 8 dimensions. Plato's Key needs 128 to 256.
So the Atlas cannot be the shared space. It can only enter as a symmetry of a larger space.
That makes test E3 below the deciding one.

## Definition of Projection

In prose. Fix a space S (a list of vectors) and a class of maps C.
A model M, with hidden state M(x) for each input x, is a projection of S if some P in C gives P(S(x)) = M(x) for every x.
Three conditions make it able to fail:

- (a) C is small and stated: signed coordinate permutations, which are exactly the orthogonal maps with integer entries.
- (b) P must reproduce every hidden state, and therefore every output read from it.
- (c) A null space of the same size without Atlas structure must fail where S succeeds.

For real LLMs, (a) becomes orthogonal maps with one scale, (b) becomes transfer accuracy as in Plato's Key, and (c) becomes a statistical comparison against the nulls fixed below.

As LexLean source: [Atlas.lex.tex](prism-init/atlas-claim/app/src/Atlas.lex.tex), definitions `act`, `reproduces`, `someMap`, `isProjection`.
It is generated, and simulated in Python first, by [gen_atlas.py](work/scripts/gen_atlas.py).

```
definition{name: act, parameters: [p : Nat, s : Nat, v : V4], result: V4, body: (signs s (permute p v))}
reproduces sp m p s 8   every x below 8 has (act p s (space sp x)) equal to (model m x)
someMap sp m 24         some permutation p below 24 and sign pattern s below 16 reproduces
definition{name: isProjection, parameters: [sp : Nat, m : Nat], result: Bool, body: (someMap sp m 24)}
```

Coordinates are Nat with an offset: 0, 1, 2 stand for -1, 0, +1. No Int, matrix or inner product was needed, so the lexicon limit did not block this toy.

## T1 to T4

Tool: `npx prism-code@0.11.8 check`, then `build`, then `verify`, in `prism-init/atlas-claim`.
Result for T1 to T4: 20 of 20 theorems proved by Lean's kernel, every one with axioms `[]`. `build`, `verify` and `check` exit 0, identities verified, level P0.
Records: [prism-check.json](work/prism-check.json) (taken before the build regenerated `CONFORMANCE.md`; the re-run after it passes), [prism-build.json](work/prism-build.json), [prism-verify.json](work/prism-verify.json).
Gate test: changing `t3_addressed_model_is_not_a_projection` to claim `true` made `check` exit 1 with `proof.rejected`. The model was then restored.

| Task | Theorems | Result | What it does not show |
| --- | --- | --- | --- |
| T1 | `t1_block_has_24_roots`, `t1_roots_are_distinct`, `t1_all_384_signed_permutations_keep_the_roots`, `t1_parameter_chain`, `t1_group_order_arithmetic` | Proved | Only one D4 block of 24 roots is built, not the 48-class Atlas. The full group order 348,364,800 is imported from `Group.T59`. Only its arithmetic (75,600 x 4,608) is proved here. 384 counts the signed permutations that keep the block, not its full automorphism group. |
| T1, full Atlas | In [E8.lex.tex](prism-init/atlas-claim/app/src/E8.lex.tex): `e8_all_120_representatives_are_roots`, `e8_the_120_classes_are_distinct`, `e8_every_class_has_56_neighbours`, `atlas_instance_has_48_distinct_classes`, `atlas_blocks_are_four_d4_blocks_of_12`, `atlas_instance_is_tight_20_inside_24_outside` | Proved | The 120 representatives and the instance A0 are the data embedded in the explorer page. That these 120 classes are all of E8's roots, and the group order, stay imported (`Roots.T5`, `Group.T59`). The 20 inside, 24 outside count agrees with the statement of `Blocks.T10b`. |
| T2 | `t2_atlas_space_projects_onto_model_a`, `t2_null_space_does_not_project_onto_model_a` | Proved | A 4-dimensional toy with 8 inputs. Condition (c) is exact here, statistical for real models. |
| T3 | `t3_address_is_injective`, `t3_addressed_model_has_the_same_states`, `t3_addressed_model_is_not_a_projection`, `t3_addressing_space_and_model_alike_keeps_the_projection` | Proved | The address is `(5x + 3) mod 8`, a stand-in. BLAKE3 itself is not defined in the lexicon, so the BLAKE3 case stays empirical (E4). |
| T4 | `t4_fixed_map_reproduces_every_output`, `t4_no_map_reaches_model_b` | Proved | Model A is an 8-row integer embedding table with a linear readout, built as an image of the block. That it is a projection is by construction. The content is that model B, one state changed, is provably out of reach of all 384 maps. |

Verdict on the formal layer: the definition is proved non-trivial on a toy. Nothing here is a theorem about a trained LLM.

What the four T3 theorems say about content addressing, precisely. An address is injective, so it names every point uniquely. Addressing the model alone destroys the projection, although every hidden state is kept. Addressing the space and the model alike keeps it. So on this toy an address is a consistent index for which point is meant, and it carries no geometry of its own. The thesis "content addresses are a universal coordinate system" is supported in the sense of naming, and refuted in the sense of position.

## The GPT-3 match: 12288 and 96

GPT-3 davinci has width 12288, 96 layers and 96 attention heads of size 128, so 12288 = 96 x 128. The Atlas chain has D8 = D6 x D7 = 96 x 128 = 12288 (`Parameters.T4`, and `t1_parameter_chain` here). The two factorizations are the same. This is not evidence yet, for four reasons:

- The GPT-3 numbers are settings its engineers chose before training. They are not something training discovered.
- Both sides draw from the same small pool, 3 x 2^k. Transformer widths (768, 1536, 3072, 12288) and depths (12, 24, 48, 96) are almost all of that form, and so are 48, 96 and 12288. Matches are expected by chance.
- 96 names different kinds of things: a count of layers or heads on one side, a count of roots in an instance on the other.
- Plato's Key transfers between widths from 1,536 to 5,120. A mechanism tied to width 12288 cannot explain that.

Measured check (script [coincidence.py](work/scripts/coincidence.py), output [coincidence.txt](work/coincidence.txt)). I took width, layers and heads from the published config files of 34 open models, plus GPT-3 davinci from its paper, and counted how many land on a fixed set of 13 Atlas numbers. The null is 20,000 random sets of the same size drawn from the integers 2^a x 3^b up to 16,384.

- 73 of 105 model settings, and 11 of 13 Atlas numbers, have the form 2^a x 3^b.
- Models with at least one Atlas hit: 16 of 35. Random sets do at least as well 14% of the time.
- Total hits: 20. Random sets do at least as well 17% of the time.
- Models hitting on width and on depth or heads together: 1, GPT-3. Random sets do at least as well 30% of the time.
- 30 of 35 models have width equal to heads times a power of two, so a width of 96 x 128 follows from choosing 96 heads.
- Only 1.9% of random sets contain both 12288 and 96. That figure is not a significance level, because GPT-3 was singled out after its match was noticed.

Result: on this test the Atlas set matches model settings no better than a random set of similar numbers. The match is not shown to be more than chance.

It would become evidence if the theory predicted, in advance, a structure inside a model that can be measured, for example that the residual space splits into 96 Atlas-indexed parts of 128 dimensions in a basis the theory names. GPT-3's weights are not public, so this cannot be tested on GPT-3 itself.

## E1 to E4: how the run was set up

The first run died after loading the first model, most likely at the 10-minute limit of the background task, and wrote no result. C: then had 0.24 GB free. After space was freed it was restarted as a detached process on the reduced sample above.

This machine has an integrated Radeon GPU without CUDA, CPU-only PyTorch, 28 GB of memory and 10 GB of free disk. The brief's models (7B to 9B) do not fit, so the run uses smaller models.
The Plato's Key page links no code and does not publish its 8,800 facts, its prompt templates or its random-rotation construction. A reproduction must rebuild the dataset.

Thresholds and nulls, fixed now, before any result:

- Replication gate. Rotation transfer must exceed 10 times the best random-rotation control and reach half of the self-swap ceiling on at least 2 of 3 pairs. If not, the setup is not a reproduction and E1 to E4 are not interpreted.
- E1. Effective dimension is the participation ratio of the shared-space spectrum, and the rank that keeps 90% of full-rotation transfer. Reported with bootstrap 95% intervals over subject-disjoint resamples.
- E2. Null: 200 Gaussian point clouds with the same size, dimension and covariance spectrum, in a random basis. Statistics: mass of pairwise angles within 5 degrees of 60, 90 and 120; k-means gap against the null for k in 8, 16, 24, 32, 48, 64, 96, 128, 192. Supported only if an angle statistic beats the 99th percentile of the null and the gap is largest at k = 48 or 96.
- E3. Constrain the map to commute with a representation of the Atlas symmetry group acting on the shared space. Null: 100 random groups of matched order and matched commutant dimension. Supported only if the Atlas constraint keeps at least 90% of unconstrained transfer and exceeds the 95th percentile of the null by at least 5 points. If both drop alike, the Atlas adds nothing.

The rules as a sealed LexLean model. The decision rules are written in [Verdict.lex.tex](prism-init/atlas-claim/app/src/Verdict.lex.tex) and proved by Lean's kernel (26 of 26 theorems across the app, `verify` exit 0). Accuracies are in tenths of a percent.

- `a_passing_pair_beats_ten_times_its_control`, `a_failed_gate_leaves_e2_uninterpreted`, `e2_support_needs_a_peak_at_48_or_96`, `a_refuted_e2_refutes_the_atlas_claim`: the rules do what the prose above says. Axioms declared: `Quot.sound`, `propext`.
- `the_atlas_claim_cannot_be_supported_while_e3_is_untestable`: no outcome of this run can yield "supported" for the Atlas-specific claim. The best possible outcome is "not testable yet"; the other is "refuted".
- `the_published_platos_key_medians_pass_the_pair_rule`: the paper's own medians (41%, 2.2%, 55%) pass the pair rule, so the gate is not set out of reach.
- The gate counts directed pairs: it passes when at least two thirds of them pass. The earlier wording, "2 of 3 pairs", did not say whether pairs were directed.
- Seal: [seal.json](work/seal.json) holds the BLAKE3 labels of the rules, the built holo, the script and the fact file, taken at 11:55 with zero result rows in the log, and posted to the Buzz channel as a public timestamp.
- Limit: the kernel proves properties of the rules. The measurements fed into them are produced by the Python script and are measured, not proved.

Amendments made before any real-model result existed:

- The first E2 null was a random rotation of the shared space. Pairwise angles and clusters do not change under rotation, so that null could never differ from the data. It was replaced by the Gaussian null above.
- E1, E2 and E4 use one fact per subject. A subject that appears under several relations has near-identical keys, which would fake clusters and leak across the E4 split.
- E3 is not testable yet, for a mathematical reason. If the Atlas group acts on the shared space as copies of its 8-dimensional representation, that representation is irreducible, so by Schur's lemma the maps that commute with it are the same as for any other irreducible 8-dimensional group. The Atlas constraint and the random-group constraint would be the identical constraint. The test can only separate them under a reducible representation with Atlas-specific structure, for example the permutation action on the 48 classes. With that choice the shared space would be 48 x m dimensional, and 48 x 256 = 12288 would get a meaning. This is a conjecture to state, not a result.

Run on this machine, with stated deviations from the brief:

- Models: Qwen2.5-1.5B (in the Plato's Key set), SmolLM2-1.7B and GPT-2 medium (not in it). The brief's 7B to 9B models do not fit: PyTorch here is CPU-only and the disk has 10 GB free.
- Facts: 9,646 facts in 26 relations from the public `evandez/relations` data, first prompt template per relation. The paper's own 8,800 facts are not published.
- "Generates the answer" is judged on the first answer token. Layers are searched at every second layer in the 22 to 38% band. Chaining and dark-memory tests are not included.
- Script: [platos_key.py](phase4/platos_key.py). Its mechanics were smoke-tested on a tiny random model before the real run.
- E4. Regress shared-space position on BLAKE3 bits of the subject token bytes, with held-out R squared against a label-shuffled null. Expected: no signal.
- All runs: 5 seeds, subject-disjoint splits, effect sizes with 95% intervals. Reduced before any result to 3 seeds, 2,098 facts (at most 120 per relation, fixed sample), 150 test swaps and 40 validation swaps per pair, because one forward pass takes about 0.6 seconds on this CPU. Intervals will be wider.

E3 has an open design question that must be settled first: the Atlas group acts on 8 dimensions, the shared space has 128 or more, so the test needs a stated representation (for example a sum of copies). Choosing it after seeing data would void the test.

## Wider survey: four more sources (read, not run)

Sources: `UOR-Foundation/atlas-embeddings`, `UOR-Foundation/f1`, `UOR-Foundation/uor-r4`, the public repos of `afflom`, and `The-UOR-Foundation-Archive`. Read through clones and the GitHub API. Nothing was built or run, so "proved" below means "stated as a Lean theorem in that repo", not checked here.

There are at least five objects called "the Atlas":

| Where | What it is | What is proved about it |
| --- | --- | --- |
| `lexlean/examples/uor-atlas`, `atlas-explorer` | 48 of E8's 120 root classes, in four D4 blocks | A large Lean proof graph. Re-check by Lean in progress here. |
| `f1` (`AtlasClasses.lean`, quoting an unpublished `uor-atlas.md`) | A byte split into scope q = 4, modality T = 3, context O = 8, giving 96 classes; a belt of 48 pages of 256 bytes, extent 12288 | Number identities by `decide`, such as `belt_extent`. The module calls itself a finite fixture. |
| `atlas-12288` (archived) | 48 pages, 256 bytes, 96 classes by `b % 96` | Nothing. `uor-r4` notes this classifier is lossy: bytes 0 and 96 collide. |
| `atlas-embeddings` | A 96-vertex graph with six-coordinate labels, mapped to 96 E8 roots | Counts by `decide`. The map to E8 is a hard-coded table; injectivity and norms are tested, edge preservation is not. The "12,288-cell action functional" origin is a placeholder that returns the constant 96. Its Lean and Rust neighbour rules differ. |
| `uor-matmul` | The parameter instance (q, T, O) = (4, 3, 8) with 96 classes | Cited from upstream, not in the repo. |

So the bridge between 12288 and the 96 classes does exist as a definition: 12288 is an address space of 48 x 256 cells, and also 96 x 128. What is still missing is a proved map from that address space to the 48-class E8 instance. The number 96 means three different things across these sources: byte classes, graph vertices, and roots in an instance.

The theory's two primary documents are unpublished:

- `uor-atlas.md`, the Atlas specification that `f1` quotes by section.
- TF1, "Formalization of the Transformer over the UOR Atlas", cited by `uor-matmul`. The only trace is `tf1-pkg/`, an untracked directory named in a `uor-r4` audit, which a later consolidation note says was left out.
- From `uor-r4` issue text, TF1 defines a spectral operator that splits a 24-dimensional carrier (T x O) into four blocks: global 1, modality T - 1 = 2, context O - 1 = 7, interaction (T - 1)(O - 1) = 14. That sums to 24. The same issue says the per-block form discards "15 of 24 dimensions", which does not match 14; the document is needed to resolve this.

Prior measurements on language models already exist, in `uor-r4`, and they lean negative:

- `archive/evidence/b3-e8-smollm2-360m-2026-09-29.json`: quantizing SmolLM2-360M weights to an E8-based 2-bit lattice code raised loss by 11.6 nats, against 0.07 for plain 4-bit rounding and 0.73 for 3-bit.
- `archive/labs/e8-orbit-memory-2026-10-11/README.md`: replacing half the MLP layers with an E8 memory stayed within the quality bar (+0.033), and the decision was "keep and iterate"; but its headline is that learned keys beat fixed E8 addresses.
- An issue testing the TF1 interaction block on a corpus closed as negative: "0 of 15 pairs qualify".
- `archive/addr_prism_correspondence.md` states that content labels "carry no order, no distance". That agrees with the T3 theorems here.

On "topological space":

- The archived `atlas` repo describes a "12,288-cell toroidal boundary". A torus on 48 x 256 cells is a precise candidate: the grid with wrap-around in both directions.
- The UTQC paper (`afflom/UOR-Atlas-UTQC`) reads a modal logic as a topology on a 24-class carrier.
- `f1`'s "Atlas topology" module proves facts about spheres and Bott periods, with no space defined.
- No source proves that the Atlas carries either topology, and none connects a topology to model representations.

On content addresses as coordinates: `uor-addr` uses BLAKE3 labels and describes a model registry; `mnist` addresses integer weight tensors by SHA-256. No source uses a content label as a coordinate for activations or tokens.

Neither `atlas-embeddings` nor `f1` mentions language models. `f1` uses no Mathlib and constructs no root system, Weyl group or group action, so it offers little to reuse here beyond its audit discipline.

## The bridge: the 96-vertex Atlas maps onto the E8 instance (proved)

Question: can the 96-vertex Atlas of `atlas-embeddings` be mapped into E8 deterministically, and how does it relate to the 48-class E8 instance?

Answer: yes. One explicit map joins the two objects, and Lean's kernel checked it. Source: [Bridge.lex.tex](prism-init/atlas-claim/app/src/Bridge.lex.tex), generated and simulated first by [gen_bridge.py](work/scripts/gen_bridge.py). App total: 33 of 33 theorems, `build`, `verify` and `check` exit 0, axioms `[]` for every bridge theorem.

| Theorem | What it says |
| --- | --- |
| `atlas_graph_has_256_edges_and_degrees_five_or_six` | The graph, computed in LexLean from the vertex number by the repo's own rule, has 256 edges and degrees 5 or 6. |
| `bridge_images_are_e8_roots`, `bridge_is_injective` | The 96 vertices go to 96 distinct E8 roots. |
| `bridge_sends_every_edge_to_inner_product_minus_one` | Every edge goes to a pair of roots with inner product -1. This is the property the repo's definition requires and never tested. |
| `bridge_sends_the_mirror_to_the_negative_root` | The mirror (flipping the last label bit) goes to negation. |
| `bridge_image_is_exactly_the_48_class_instance` | The image is exactly the 96 roots of the explorer's 48-class instance. This is the bridge between the two Atlases. |
| `bridge_is_not_induced_every_image_root_has_20_partners` | Each image root has 20 image roots at inner product -1, while a vertex has 5 or 6 neighbours. So the Atlas graph is a proper part of the instance's geometry: 256 of its 960 such pairs. |

Gate test: swapping two entries of the map made `check` exit 1, rejecting the edge and mirror theorems. The map was then restored.

Three limits, stated plainly:

- The map is one of many. The search found it in under a second, and found other maps just as fast. "Injective and edges go to inner product -1" is a weak condition, so nothing here shows the map is canonical or unique up to symmetry, as `atlas-embeddings` claims.
- The repo's own "certified" table does not satisfy its own definition. Under the vertex and root orderings in its source, it sends 52 of 256 edges to inner product -1, and the mirror to the negative root for 32 of 96 vertices. This is from my reconstruction of its orderings in [bridge_solve.py](work/scripts/bridge_solve.py), not from running its code.
- An induced embedding (edges exactly where the inner product is -1) onto the instance is impossible, by the count above. Whether one exists onto some other 96 roots is open: a search of 200,000 steps found none and proves nothing.

## Second bridge: byte classes to label vertices (proved, with an obstruction)

Question: are the 96 byte classes of the Atlas specification the same object as the 96 label vertices?

Answer: they can be identified so that the specification's three transforms become symmetries of the label graph. Source: [Classes.lex.tex](prism-init/atlas-claim/app/src/Classes.lex.tex), generated and simulated first by [gen_classes.py](work/scripts/gen_classes.py). App total: 39 of 39 theorems, `build`, `verify` and `check` exit 0, axioms `[]`.

The identification. A class is (scope h below 4, modality d below 3, context l below 8), with index 24h + 8d + l as in `f1`. It goes to the vertex whose three-valued coordinate is d, whose side bit is l mod 2, and whose four cube bits are the Gray codes of h and of l div 2.

| Theorem | What it says |
| --- | --- |
| `classes_and_vertices_are_in_bijection` | The identification is one to one and onto. |
| `sigma_is_a_symmetry_of_the_atlas_graph` | Rotating the scope sends edges to edges and non-edges to non-edges. |
| `tau_is_a_symmetry_of_the_atlas_graph` | The same for rotating the context. |
| `mu_is_a_symmetry_of_the_atlas_graph` | The same for reflecting the modality. |
| `the_transforms_have_orders_four_eight_and_two` | The orders match the specification, and the two rotations move every class. |
| `tau_commutes_with_the_mirror_on_no_class` | The context rotation and the graph's mirror disagree on all 96 classes. |

Gate test: replacing the Gray code by the plain binary code made `check` exit 1, rejecting the scope and context theorems. The model was then restored.

What the last theorem costs. In the first bridge the mirror goes to negation in E8. Negation commutes with every linear map. So under this identification the context rotation cannot act on E8 as a linear symmetry while the mirror acts as negation: the two bridges cannot both be made to respect the E8 geometry at once. Either the identification, the mirror convention, or the expectation that the transforms are E8 symmetries has to give. The specification document would say which.

Two assumptions to check against the specification when it is available:

- The reflection of the modality is read as d to 2 - d. The `f1` file states only that it is an involution.
- The identification is one that works, found by construction. Nothing shows it is the one the specification intends, or that it is unique.

## The conflict resolved (proved)

Which of the three things gives: two of them. The identification changes, and the mirror convention is dropped. In return the two rotations become genuine E8 symmetries.

How it was found. I computed every isometry that maps the instance's 96 roots to themselves: 9,216 of them, which is 2 x 4,608 and agrees with the gauge-group order in the LexLean Atlas source. Then an exhaustive search, by stages ([equivariant2.py](work/scripts/equivariant2.py)):

| Stage | Survivors |
| --- | --- |
| Commuting pairs, one of order 4 and one of order 8 | 29,568 |
| Pairs that move every root, so they can play the scope and context rotations | 4,608 |
| With four group elements that send every root to inner product -1 and form a 4-cube | 4,608 |
| With the three levels joined at inner product -1 | 4,608 |
| With the modality reflection (d to 2 - d) also preserving inner products | 0 |

In all 4,608 cases the four edge directions are the scope rotation and the scope rotation composed with two context steps, up to a shift. The context double-step alone, which the second bridge used, is never an edge direction. That is why the second bridge could not be made to respect E8.

What is now proved. Source: [Equivariant.lex.tex](prism-init/atlas-claim/app/src/Equivariant.lex.tex), generated and simulated first by [gen_equivariant.py](work/scripts/gen_equivariant.py). App total: 53 of 53 theorems; `build`, `verify` and `check` exit 0; 47 theorems use no axioms and 6 declare `Quot.sound, propext`.

| Theorem | What it says |
| --- | --- |
| `classes_and_vertices_are_in_bijection` | The new identification of the 96 byte classes with the 96 label vertices is one to one and onto. |
| `the_three_transforms_are_symmetries_of_the_graph` | All three transforms send edges to edges and non-edges to non-edges. |
| `the_map_is_a_bijection_onto_the_48_class_instance` | The classes go one to one onto the 96 roots of the instance. |
| `every_edge_goes_to_inner_product_minus_one` | All 256 edges. |
| `sigma_preserves_every_inner_product`, `tau_preserves_every_inner_product` | Each rotation keeps all 9,216 inner products among the images. Since the images span the 8-dimensional space, each rotation is a linear symmetry of E8 that maps the instance to itself. (The step from "keeps inner products" to "linear" is standard linear algebra and is not itself in the model.) |
| `negation_is_the_half_turn_of_the_context` | Negation in E8 is the context rotation applied four times. |
| `the_modality_reflection_does_not_preserve_inner_products` | Read as d to 2 - d, the reflection is a symmetry of the graph and not of E8. |

Gate test: claiming the reflection does preserve inner products made `check` exit 1.

What gave way, precisely:

- The mirror. In the first bridge the graph's mirror (the last label bit) was negation. Here negation is the half-turn of the context. The graph's mirror keeps no special role in E8.
- The identification. Edges inside a level join a class to its scope neighbours and to its scope-plus-two-context-steps neighbours.
- The modality reflection cannot be saved in this reading, and the reason is simple: it fixes the 32 middle classes, and a linear map that fixes that many roots of the instance is forced. The specification's reflection must be a different map. The F1 file states it only on a two-valued quantity, which suggests it is not d to 2 - d.

Scope of the search. It covers every identification in which each of the three levels is one orbit of the two rotations. It does not cover identifications that mix the two outer levels.

Not unique. 4,608 pairs survive. Whether they are one solution up to the instance's symmetries is not determined. The model fixes one.

## Content addressing: what it anchors, and the limit of "universal lossless encoder"

The unified object now has one address. [atlas-core.json](atlas-core.json) lists the 96 cells. Each cell carries its structural coordinate (class, scope, modality, context, label, E8 root) and the BLAKE3 address of that coordinate record; the whole object has the address `blake3:b5f1bc92...535b47`. [atlas-seal.json](work/atlas-seal.json) holds the addresses of every model file and of the built holo, `blake3:729f035f...7342363`, which carries the proofs. Anyone can recompute the addresses and replay the proofs. In that sense the object is self-verifying.

One blocker on doing more of this inside LexLean: binding a data file to a model by its address (LexLean's `artifact` form) needs project schema 2, which `prism-code` 0.11.8 refuses (`LLC0103`). So the tables are inside the model source, and the addresses are computed outside the model.

Proved limits ([Limits.lex.tex](prism-init/atlas-claim/app/src/Limits.lex.tex)):

- `the_belt_address_is_lossless`, `the_belt_has_exactly_12288_addresses`: page and byte map one to one onto 12,288 addresses, checked over every cell.
- `the_class_of_a_byte_loses_information`: bytes 0 and 96 have the same class. 256 bytes cannot map one to one into 96 classes.
- `one_belt_cell_holds_fewer_than_14_bits`: 12,288 is less than 2^14.

What follows for "a universal lossless bijective encoder in which everything, including every LLM, is a projection of the Atlas":

- A finite object cannot hold everything losslessly. A model has billions of numbers; a cell holds under 14 bits. No bijection from models to cells exists, by counting.
- What does exist is ordinary and exact: any data is a sequence of bytes, and each byte, with a page number, is a belt address. That is lossless and bijective, and it is positional notation. It says nothing about what the data means.
- A projection that keeps structure is necessarily lossy. Projecting a model's 1,536-dimensional state onto anything built from a 96-element object discards most of it. The scientific question is whether what survives is the part that matters. That is the experiment, and it is still open.
- A hash addresses and verifies. It does not place. Position comes from the structural coordinate.

So the consistent form of the vision: the Atlas is a finite, exactly specified, self-verifying coordinate object; data is addressed into it losslessly as byte sequences; and a model is projected onto it lossily, with the claim that the projection keeps what matters. The first two parts are now proved or trivially true. The third is the only part that is a discovery if true, and nothing yet supports it.

## A canonical definition of the Atlas: draft, with what is proved

What can be written down today as one object, each part marked by its status.

1. Parameters. (q, T, O) = (4, 3, 8), giving 96 = q x T x O, 24 = T x O, 128 = 2^(O-1), 12288 = 96 x 128 = 48 x 256. Proved here as arithmetic (`t1_parameter_chain`).
2. The label graph. 96 vertices, labelled by five bits and one three-valued coordinate; 256 edges; a mirror that pairs the vertices into 48 pairs. Proved here.
3. The E8 realization. 120 root classes, each with 56 neighbours; the instance of 48 classes in four D4 blocks, tight 20 inside and 24 outside. Proved here. The count of instances (75,600) and the symmetry group order (348,364,800) are in the LexLean Atlas source; the re-check by Lean is running.
4. The bridge from 1 and 2 to 3. Proved here in its resolved form: byte classes, label vertices and instance roots are one set of 96 cells, the two rotations are E8 symmetries, and negation is the context half-turn.
5. The address belt. 48 pages of 256 bytes, 12288 cells; a byte goes to one of 96 classes. Defined in `f1` from the unpublished `uor-atlas.md`. Not yet connected by any theorem to parts 2 to 4.
6. A topology. Not defined in any source. Two candidates are named: a torus on the 48 x 256 belt, and the graph itself with its path distance.
7. Projection of a model. Defined here on a toy and proved able to fail. Not established for any trained model.

Open bridges, in the order I would attack them:

- Byte classes to label vertices: done, see the second bridge above. What remains is an identification that also respects the E8 geometry, or a proof that none exists.
- Belt to instance. State what a cell of the 12288 belt is in E8 terms. 96 x 128 suggests (root of the instance, half-integer root), since E8 has 128 half-integer roots. That is a guess to test, not a result.
- Uniqueness. Find the extra conditions that make the bridge unique up to E8 symmetry, or show none do.

On content addresses as coordinates. Two different things are being called a coordinate:

- A structural coordinate: the label, the class index, the belt address. It has neighbours and distance, so one can navigate by it.
- A content address: a hash of the bytes. It is unique and self-verifying, and it has no neighbours and no distance. The T3 theorems here, and `uor-r4`'s own note ("no order, no distance"), say the same.

The version of the thesis that is consistent with everything proved: an object's place in the Atlas is a structural coordinate, and its content address is the certificate that the object at that place is the one claimed. Navigation uses the first; trust uses the second. A hash cannot do both jobs.

## Does an integer-only representation enable the result?

Short answer: it is needed for determinism, addressing and proof, and it does not by itself decide the claim. The missing piece is a statement, not precision.

What the two repos contain (read, not run; file references are in the study notes):

- `prism-hologram-ai` does run models, contrary to the brief's lead and to its own README. Its conformance rows describe an integer-only forward pass for Qwen3, Qwen2.5 and Llama, a float audit that refuses any float operation between the admitted bytes and the token ids, and the same bits on a second run. Agreement with the float models is measured, not proved (for Qwen2.5, 54 of 55 positions). No step of a real model is proved in Lean: its own notes say that is out of reach, and that this LexLean proves nothing about a product of two variables.
- `uor-matmul` is an exact integer matrix-multiply library. It has no proofs in the repo: its theorems are cited from an upstream `UorMatMul.lean` that is not included. It uses SHA-256 for its addresses, not BLAKE3, so the stack does not yet have one address function.
- `uor-matmul` uses "Atlas" for the parameter instance (q, T, O) = (4, 3, 8) with 96 classes, the same chain as the explorer. It cites an upstream document, "TF1, Formalization of the Transformer over the UOR Atlas". That document is in none of the five repos studied. It is the place where the thesis is presumably stated, and I have not seen it.
- Neither repo mentions 12288, and neither claims that LLMs are projections of the Atlas.

What integers give:

- Determinism. Float results differ by machine, thread count and library, so the same hidden state has different bits and a different content address on two machines. With integers the hidden state is one fixed object, and its address means something.
- Provable statements. A quantized model is a finite integer function, so exact theorems about it can be stated. Today that reaches toy sizes only.
- A reproducible experiment, checkable bit for bit by anyone.

What integers do not give:

- A verdict. Whether the shared space has Atlas structure is the same question in either arithmetic. Float error is around one part in ten million; the effects measured are tens of percentage points. Rounding is not what stands between the data and the answer.
- A rotation. Plato's Key aligns models with a real orthogonal matrix. The only orthogonal matrices with integer entries are signed permutations (proved here for the 4-dimensional block: exactly 384). So an integer-only projection must do one of two things: approximate the rotation in fixed point with a stated error bound, or restrict to an integer group.
- Scale. Lean cannot evaluate a real model's step, by that repo's own account.

Where the Atlas and integers do fit together. The symmetry group of the E8 lattice acts by integer matrices in a lattice basis. So there is a sharp, finite, integer-only version of the thesis: after one fixed change of frame, the map between any two models is a symmetry of copies of the E8 lattice. This is well-posed and could fail. It still needs the frame to be named in advance.

The next test this suggests, which can run on the models already here: quantize the keys to fixed point, address each key matrix with BLAKE3, and compare the best signed-permutation alignment against the Procrustes rotation. If models aligned by signed permutation in their own neuron basis, an integer-only projection would work as it stands. I expect it to fail, since the models have different widths and no shared neuron basis, and that expectation is recorded here before running it.

## Strongest claim the evidence supports

The 48-class E8 Atlas instance exists as a kernel-checked object, and there is a kernel-checked definition of "projection" under which an Atlas-shaped space passes, a same-size null space fails and a content address fails on a 4-dimensional integer toy; nothing yet connects either to any trained LLM.

## Blockers

- `lexlean verify` on `uor-atlas` did not run. The LexLean MCP gateway refused the project (`project-refused`; it is language 1.0, the gateway serves 1.2). `prism-code check` refused it too (`LLC0103`, unsupported project schema `lexlean/project/2`). Building the `lexlean` CLI from the clone was blocked by this session's permission classifier. Until one of these is lifted, the E8 Atlas theorems rest on the repo's recorded audit, not on this run.
- Phase 4 needs about 15 GB free on C:, or a machine with a CUDA GPU.
- "Topological space": nothing in any source gives the Atlas a topology. As built and proved, it is a finite set of root classes with an adjacency relation and a symmetry group. The thesis needs to say which topology it means before that word can be tested.

## Open questions and the next experiment

- What exactly are the 12,288 coordinates, as a set with structure, and is there a map from them to the 48 classes that a theorem can state?
- Which representation of the Atlas group on a 128 to 256 dimensional space does the theory predict? Without it E3 cannot be run fairly.
- The next experiment that would most change the verdict is E3. A real effect there is the only result that makes the shared space the Atlas and not merely a shared space.
