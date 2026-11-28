# Applying the Atlas to the LLM question: formal round

2026-11-28, local. Brief: [ATLAS-APPLIED.txt](ATLAS-APPLIED.txt). Integers only from this round on.

## Answer after this round

Still unmeasured, in all three senses (code, configuration, symmetry). This round did the part that needs no model: it produced the null the measurements need, ruled out one whole family of claims, and defined the class of models the claim can be a theorem about. No experiment on a real model was run in this round.

Status of each statement: **Proved** means Lean's kernel accepted it in this run (app at 97 of 97 theorems; `check`, `build`, `verify` exit 0; holo `blake3:ac8f494e41a2e1f49b9012190d96053c76552e079b566b164adbcb179001d5d8`). **Computed** means an integer-only script produced it. The new theorems are in [Applied.lex.tex](prism-init/atlas-claim/app/src/Applied.lex.tex).

## Q1. A decoy exists. The census does not pin down the Atlas

Found by search among the 240 vectors the Atlas generates: another set of 96 vectors, in 48 opposite pairs, that shares 32 vectors with the Atlas.

| | Atlas | Decoy |
| --- | --- | --- |
| Every cell sees 1, 20, 54, 20, 1 | yes | yes |
| Tight frame | yes | yes |
| Count of mutual +1 neighbour pairs at a cell | 168 at every cell | 162 at one cell, 172 at another |

- Proved: `the_decoy_has_the_census_and_frame_of_the_atlas`.
- Proved: `the_decoy_is_not_the_atlas_its_cells_are_not_all_alike`. In the Atlas every cell can be moved to any other by a symmetry (proved earlier), so a count made at a cell is the same everywhere. In the decoy it is not. So the two are different objects.

What this gives. A null of the same size, same census and same frame, with the Atlas's uniformity removed. Any test where the decoy does as well as the Atlas shows the Atlas-specific structure is doing nothing.

What it costs. "96 vectors, tight frame, census 1, 20, 54, 20, 1" is not a definition of the Atlas. What singles the Atlas out is that all its cells are alike.

Search details (computed): 312 restarts found 6 solutions, all with the decoy's local structure. The search did not rediscover the Atlas, and nothing shows it found every type.

## Q2. Atlas symmetry says nothing in 8 dimensions

- Computed, exactly: the only linear maps of 8-dimensional space that commute with the four generators are multiples of the identity. The space of such maps has dimension 1 ([exact.py](work/scripts/exact.py), exact fractions).
- Consequence: a claim of the form "this 8-dimensional map respects the Atlas symmetry" can only be true of a scaling. Any hypothesis of that form is empty. The symmetry test must use the action on the 96 cells.
- Not proved in LexLean. Blocker: it needs the rank of a system of signed linear equations, and the app has no practical signed arithmetic.

The 96-cell action is where structure lives:

- Proved: `seen_from_one_cell_there_are_eleven_kinds_of_pairs`, with sizes 1, 12, 8, 24, 16, 6, 6, 2, 12, 8, 1.
- Computed: a kind is exactly the inner product together with the pattern of shared blocks. This answers the open question from the self-study: the split of the 54 right-angle neighbours into 2, 6, 6, 16, 24 is explained entirely by the six block systems.
- So a map on the 96-cell space that respects the symmetry has 11 free numbers, one per kind.

## Q3. The class the claim can be a theorem about

Definition. A layer on the 96 cells is Atlas-symmetric if its weight between two cells depends only on the kind of the pair.

- Proved, one theorem per generator: `a_layer_weighted_by_kind_commutes_with_the_scope_rotation`, `..._the_context_rotation`, `..._the_first_involution`, `..._the_second_involution`. The toy layer uses 11 distinct weights, so these four theorems also show the generators preserve the kinds.
- Proved: `a_layer_that_reads_the_level_does_not_commute`. A layer that also looks at the level (a chosen structure, not a forced one) breaks the symmetry, by explicit witness.

So "every LLM is a projection of the Atlas" has a precise form that can be a theorem: for models in this class, behaviour commutes with the symmetries. Whether a trained model is near the class is a measurement, and it is the symmetry hypothesis (Q6).

One tool limit met: a single theorem covering all four generators made `prism-code` exit with an internal error (code 70) instead of a diagnostic. Split per generator, it passes.

## Q4, formal part. The coding map

- Proved: `nearest_cell_coding_sends_every_cell_to_itself`. Coding is integer arithmetic: the cell with the largest inner product, lowest index on ties.
- This is the map the code hypothesis will apply to a model's state, eight coordinates at a time.

## Integers only: what is and is not float-free

Float-free now:

- Every theorem (the kernel uses exact arithmetic).
- This round's computations: [exact.py](work/scripts/exact.py) and [gen_applied.py](work/scripts/gen_applied.py) use integers and exact fractions.
- Recomputed exactly this round: the rank of the vectors (8) and the 8-dimensional commuting maps (dimension 1).

Earlier results that used floating point, and their standing:

| Result | Where the float was | Standing |
| --- | --- | --- |
| Symmetry count 9,216 | Proposing each candidate symmetry | Each one was then accepted only by an exact integer test, so the list is exact |
| Canonical address `d9735349...` | Rank decisions | Being recomputed with exact rank ([canonical_int.py](work/scripts/canonical_int.py)); result pending |
| Spectrum of the -1 relation | Eigenvalues | Float. Not yet redone exactly |
| The decoy search | None in the acceptance test | The search used random numbers; the decoy itself is checked by the kernel |
| The first LLM experiment | The whole pipeline | Float. Its verdict was computed by the kernel from integer counts |

The limit that cannot be removed on this machine: running a language model. PyTorch computes in floating point. The only integer-only engine in the UOR sources is the one in `prism-hologram-ai`, which is not built here and exposes no hidden states. So for Q0 and Q4 to Q7 there are two routes:

- Route A. The model's forward pass is the single float step. Its hidden states are rounded once to fixed-point integers and content-addressed. Everything after that is integer: coding, counting, verdicts. Runs today.
- Route B. Use the integer engine end to end. Needs that engine built on this machine and a way to read a hidden state out of it. Not available today.

## Not done in this round

- Q0, the improved replication protocol: not sealed, not run.
- Q4 to Q7: not run. They wait on Q0 and on the choice between routes A and B.
- The exact symmetry count and the 8-dimensional result stay computed, not proved.

## What the Atlas contributed that a null of the same size did not

Nothing yet: no measurement has compared them. What exists now is the comparison itself, with its null built and proved.

## The next step that would most change the verdict

Q4 on saved, integer-rounded keys: Atlas code against the decoy code, a rotated Atlas, random 96-point codes and a fitted code, at equal bits. If the decoy and the rotated Atlas do as well as the Atlas, the claim fails in its plainest sense.
