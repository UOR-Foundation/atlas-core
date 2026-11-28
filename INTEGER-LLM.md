# Every part of an LLM as an integer operation: what is possible, and what the Atlas adds

2026-11-28, local. Integers only. App at 110 of 110 theorems; holo `blake3:582f6d81145a2a8586af1ec824ffd83515a8fafdaa0ea4b28af0e4497efb3107`.

## A correction first

Earlier I wrote that exact equality with the original float model is "not achievable by anyone". That was too strong, and the distinction matters for the design.

- What is impossible: computing the real-number transformer exactly. Exponentials and square roots of most inputs have no finite expansion.
- What is possible: reproducing a float model bit for bit. A float model is not the real-number transformer. It is a specific rounded computation, and every IEEE operation is a finite, exactly specified function on bit patterns. Integers can emulate it exactly.
- The catch: "the original float model" is not one object. Its output bits depend on the order of additions, which changes with the library, the thread count and the hardware. So one order has to be chosen and fixed. Once it is, that computation is canonical, and an integer engine can match it exactly.

So there are three routes to "every operation is an integer operation". They differ in what "the model" is.

## The three routes

| | Route 1: emulate | Route 2: round once | Route 3: exact by construction |
| --- | --- | --- | --- |
| The model is | The float model with one fixed order of operations | An integer model derived from the float one | A new model whose operations are exact |
| Rounding | The same roundings IEEE specifies, done in integers | One stated rounding per stage | None |
| Equal to a float run | Yes, bit for bit, to the canonical run | No. Agreement is measured | Not applicable: it is a different model |
| Needs retraining | No | No | Yes |
| Where the Atlas helps | Nowhere | Nowhere | Position, products, selection, normalisation |
| Prior art | Software floating point | Hologram's engine | TF1 and uor-r4 aim here |
| Cost here | Slowest | About 23 s per pass on GPT-2 medium (measured) | Unknown until built |

Routes 1 and 2 make an existing LLM integer. Route 3 is the only one where the Atlas does real work, and it does not give you an existing LLM: it gives a class of models that are exact by design. Whether a model in that class can be as capable as a float LLM is an open empirical question, and uor-r4's attempts so far lean negative.

## What the Atlas contributes to Route 3

Each row is an operation a transformer needs, the reason it is inexact today, and the exact replacement.

| Operation | Why floats round | Exact replacement | Status |
| --- | --- | --- | --- |
| Position marking | Rotations by angles need sines and cosines | Exact rotations of the lattice. Products of reflections in the 240 vectors have periods 1 to 30. Four blocks of 8 coordinates with periods 30, 14, 24, 18 mark 2,520 positions with no rounding, and the relative position of two tokens is itself one of these rotations | Computed ([exact_ops.py](work/scripts/exact_ops.py)). The context rotation's own period of 8, and that it preserves every inner product, are proved (`tau_preserves_every_inner_product`) |
| Products | Sums of rounded float products | The inner product of any two of the 240 vectors is one of five integers. A product of two coded vectors is an integer gain times a table entry | Among cells: proved (`every_cell_sees_1_20_54_20_1`). Among all 240: computed |
| Selection (attention) | The softmax needs exponentials | Hard selection: take the candidate with the largest integer score, earliest on ties. No division, no exponential | Proved to commute with all four generators: `hard_selection_commutes_with_...` |
| Normalisation | Needs a square root and a division | Code to the nearest cell: the direction becomes one of 96 exact unit vectors, the size an integer gain | Coding proved exact on cells: `nearest_cell_coding_sends_every_cell_to_itself` |
| Analysis and synthesis | Not needed today | Tight frame: the sum over cells of squared inner products equals 96 times the squared length, exactly | Proved (`the_vectors_form_a_tight_frame`) |
| Symmetric layers | Not available today | A weight that depends only on the kind of the pair: 11 integers per layer | Proved (`a_layer_weighted_by_kind_commutes_with_...`) |

Limits of these contributions:

- Exact position marking stops at 2,520 positions. The exact rotations of this lattice have periods no greater than 30, and more blocks do not raise the least common multiple. Longer contexts need a digit scheme, which gives up the simple relative-position property.
- Coding is coarse: 96 directions for 8 coordinates, about 6.58 bits. Fine detail needs several stages.
- Hard selection is not the softmax. A model has to be trained with it.
- None of this makes an exponential exact. It removes the need for one.

## The two stages floats cannot avoid, proved in integers

For Routes 1 and 2 the rounding rule and the square root are the foundation. Both now have a proved integer reference ([ExactOps.lex.tex](prism-init/atlas-claim/app/src/ExactOps.lex.tex)):

- `rounding_a_shift_is_within_half_a_step_and_ties_go_to_even`: dividing by 2, 4 or 8 with rounding lands within half a step of the true value, and exact ties go to the even neighbour. Checked for every input below 512.
- `the_integer_square_root_is_exact_below_1024`: the result r satisfies r squared at most n and n below (r + 1) squared, for every n below 1,024.

These are bounded checks, not proofs for all integers. Blocker: this LexLean proves nothing about a product of two variables, so the general statements are out of reach. The bounded versions cover the ranges an engine would use them on only if its values stay inside those ranges, which they do not yet.

## Canonical, deterministic, formally verified: what each word can mean here

- Deterministic. Any integer engine with a fixed order of operations. Achievable in all three routes.
- Canonical. One agreed definition that every implementation must match. The way to get it with Prism: the LexLean definition is the reference. It is executable, so the holo itself computes the operation. A fast engine is then accepted only if it returns the same integers as the holo on recorded vectors. The model's address names the reference.
- Formally verified. Three levels, to be kept apart:
  - The operation's definition has proved properties (done for rounding, square root, coding, selection, on bounded ranges).
  - The fast engine equals the definition. Tested by vectors, not proved. Hologram states the same limit for its Rust code.
  - The integer model equals the float model. True by construction in Route 1, measured in Route 2, not applicable in Route 3.
- Content-addressed. Weights, every hidden state and every result get a BLAKE3 address. The probe already produced one for a real integer weight tensor.

## What I recommend building, in order

1. Route 2 engine for GPT-2, in Python integers, with each stage defined first in LexLean and the engine tested against the holo's vectors. It gives the integer hidden states the experiments need. Measured cost: about 23 seconds per pass on GPT-2 medium, about a quarter of that on GPT-2 small.
2. Run the sealed code test (Atlas code against the decoy and the other nulls) on that engine. The rules are already proved and sealed (`blake3:ac3b3210...c5dfc5`).
3. A Route 3 toy: one exact layer on the 96 cells with exact position rotations, kind-weighted mixing and hard selection, with every property proved. This is where the Atlas thesis can be stated as a theorem about a class.
4. Route 1 only if bit-for-bit equality with a canonical float run becomes a requirement. It is the slowest and the Atlas plays no part in it.

## Not established

- That a Route 3 model can match a trained LLM in capability.
- That the Atlas code keeps what matters in a real model. That is the sealed test, not yet run.
- Any integer engine on this machine beyond the probe. Hologram's could not be built here.
