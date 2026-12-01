# The Atlas programme: three phases

2026-12-01, local. This is my part of the research: the Atlas side of the question "is the Atlas the shared coordinate system for what models represent?".

## Overall objective

Decide, with results that could have failed, whether the Atlas is the shared coordinate system for what models represent. A shared space is not enough: the Atlas must beat a decoy of the same size. If it does not, the LLM form of the thesis is retired and the Atlas stays what it is proved to be, a self-verifying addressing object.

## Phase 1: Declare

**Objective.** Turn the Atlas from a verified object into a prediction someone else can test without asking me anything.

| Deliverable | Where | Status |
| --- | --- | --- |
| The 96 cells, three attributes, four generators, table of inner products, kind of every pair; the same for the decoy; each addressed | [atlas-tables.json](handoff/atlas-tables.json), built and checked by [make_tables.py](work/scripts/make_tables.py) | Done |
| Proofs behind the tables | App, 163 theorems: generators keep every inner product; 11 kinds of pairs; the decoy's cells are not all alike; rules total and fair | Proved |
| How 8 dimensions become more | Three declared lifts: copies, a code per chunk of 8, a symmetry acting on 96 dimensions | Stated; the first two were tested on GPT-2 |
| Predictions and thresholds, sealed | Phase 2 below | Sealed before the run |

Checked while building the tables (computed): each generator is a permutation that keeps all 9,216 inner products; the group moves any cell to any other; the orbits of pairs number exactly 11; every Atlas cell lies in 84 triangles of neighbours, while the decoy's cells lie in 81 to 86.

## Phase 2: Controlled test

**Objective.** Show cause at small scale. If the task statistics carry the Atlas's table, does the Atlas's structure come out in the code that separately trained networks invent, and does this work better for the Atlas than for the decoy?

Design: [atlas_pods.py](pods/atlas_pods.py). It is a standard signalling game written for this study.

- 96 objects. A sender sees one and emits 8 numbers in [-1, 1]; noise is added; a receiver outputs a distribution over the objects.
- The table enters only through the task: confusing an object with a similar one costs little, by the rule q(j | i) proportional to exp(G[i][j] / 2). The networks never see the table.
- A group is 4 senders and 4 receivers trained together. Six groups per condition, each from its own seed.
- Two conditions: the Atlas's table and the decoy's table. Same counts of each inner product in every row; only the Atlas's is unchanged by a group that moves any cell to any other.

Three measures per group: accuracy; fidelity (agreement between the table and the inner products of the group's codes, exact integers, parts per 1000); transfer (another group's senders speak to this group's receivers through a fitted rotation and scale, scored on sealed objects against a null and a ceiling).

**Predictions and rule, fixed before the run.**

- **Gate.** A condition counts if at least 5 of its 6 groups reach 50 percent accuracy. Otherwise: not interpreted.
- **Structure in, structure out.** Reported as a count: in how many of the 12 groups the code agrees with its own table more than with the other table. This is the conditional reading; I expect 12 of 12.
- **The Atlas-specific claim.** The Atlas condition is learned more faithfully and transfers better than the decoy condition. For each measure, compare every Atlas group with every decoy group (36 comparisons) and count how often the decoy group does at least as well ("ahead"). By the proved definitions of `StructureRules.lex.tex`: supported if ahead is 0 of 36 on both measures; ordinary if ahead is at least 4 of 36 on either; otherwise inconclusive. Ordinary means refuted for this claim.
- **My expectation.** Structure comes out in both conditions, and the Atlas is ordinary: the decoy's table is learned as well.

**What it can and cannot show.** It tests whether Atlas structure put into the statistics comes out, and whether the Atlas's uniformity makes that easier. It does not test whether natural data has Atlas structure. That is Phase 3.

**Checked before sealing.** Training was run once on a third table that is neither the Atlas nor the decoy ([pods-tuning.json](work/pods-tuning.json)): accuracy 98 to 99 percent, fidelity 652 to 820, transfer R 457 to 620. The settings were not changed after that. Training uses floating point, declared as an instrument; all reported numbers are whole-number counts or exact integer computations on codes rounded once.

## Phase 3: Real models

**Objective.** Show that it holds where it matters. Map each model once into Atlas coordinates and test whether function transfers between models through the Atlas as well as it does directly, including for a model the maps never saw.

| Step | Detail |
| --- | --- |
| Hub | Each model's keys are mapped by one rotation and scale into a hub of copies of the 8-dimensional Atlas space, and coded there by the 96 cells |
| Null | The identical hub built on the decoy. Only a lead over the decoy counts |
| Test | Model to hub to model transfer against direct pairwise transfer, on a model left out of the fitting |
| Rule | The sealed `CodeRules.lex.tex`: gate, five-point margin, at least two directions |

**Status: designed, not runnable here.** It needs models of 1.5 billion parameters or more, several thousand shared facts and a GPU. Two attempts on this laptop reached 17 to 29 percent transfer against the 30 the gate needs, and the models were deleted on 30 November to free the disk. Keys for three models are kept in `work/scale2/`.

## Stopping rule

The LLM form of the thesis counts as supported only if the Atlas beats the decoy in Phase 2 and in Phase 3. If Phase 2 comes out ordinary, Phase 3 still decides, but with the prior against it.

## Results so far

Added after the sealed runs; the text above is as sealed.

- **Phase 1:** done.
- **Phase 2:** run twice. Refuted both times: structure put in comes out for the Atlas and the decoy alike, and the Atlas shows no lead that survives a change of seeds. See [PHASE2-RESULT.md](PHASE2-RESULT.md).
- **Phase 3:** designed, not run. It needs a GPU and the models.
