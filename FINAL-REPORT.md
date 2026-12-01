# Is every LLM a projection of the Atlas? Final report of the round

28 November to 1 December 2026. Repository: https://github.com/UOR-Foundation/atlas-core. Every run that was started is finished or was deliberately dropped; section 9 says which.

Status words: **Proved** means Lean's kernel accepted it (LexLean 1.2 through prism-code 0.11.8; app at 167 theorems). **Computed** means an exact integer script produced it. **Measured** means it came from running a model, under rules sealed by BLAKE3 before the run, with the verdict computed by the kernel from raw counts.

## 1. Answer

Not supported in any form tested, and refuted in four. As worded, the claim is ill-posed: it is true under any definition that hashing also satisfies, and such a definition says nothing about models. In every sharpened form where the Atlas met a null of the same size, it tied or lost. The Atlas itself holds up as a mathematical object.

## 2. Verdicts

| Question | Verdict | Basis |
| --- | --- | --- |
| The claim as worded | Ill-posed | Trivial under any definition a content address satisfies (proved on a toy) |
| The Atlas as one self-verifying object | Proved | Section 3 |
| Atlas cells as anchors: description unchanged by the symmetries, and lossless | Proved | Not specific to the Atlas; any evenly spread anchor set does the same |
| Atlas as a code for a model's state, GPT-2 small and medium | Refuted | Atlas 44, decoy 49 of 120; Atlas 26, decoy 24 of 75 |
| Same, each code turned to fit the model | No advantage; one model only | GPT-2 small: Atlas 86, decoy 97 of 240. GPT-2 medium not run |
| The forced blocks of 24 predict the relation of a fact | Refuted | Turned copies of the Atlas do as well in 49 and 116 of 200 cases |
| The Atlas's table of inner products is present in the states | Refuted in the replication | Section 5: in all five models, symmetric tables that are not the Atlas fit as well |
| Symmetry test | Not run | By a rule fixed in advance it needs the configuration question supported first |
| Controlled test: Atlas structure supplied in the task | Refuted, twice | Section 6 |
| Shared space at 1.5 to 1.7 billion parameters | No verdict | Gate closed: 17 percent transfer against 30 needed. Atlas and decoy tied at 38 of 300 |

## 3. The Atlas as a verified object

- **One object.** The 96-class Atlas and the E8 Atlas are the same: 96 cells = 96 byte classes = 96 graph vertices = 96 roots of E8. The bridge is proved.
- **Shape.** 96 vectors in 8 dimensions, in 48 opposite pairs. From every cell the inner products fall in the same counts (1, 20, 54, 20, 1). The vectors are spread evenly over all 8 dimensions. Any cell can be moved to any other. Proved.
- **Forced by the object.** Six nested block systems (2, 4, 8, 16, 24, 48), the four scopes (the blocks of 24), negation, and 11 kinds of pairs. Proved; the 11 kinds are also the orbits of pairs (computed).
- **Chosen, not forced.** The three levels, the eight contexts, the 256-edge graph (1 of 144) and the rotation group (1 of 36). Proved not preserved.
- **Not produced.** 12,288, 128, 256, a topology. The match with GPT-3's width stays a coincidence.
- **A decoy exists.** 96 vectors with the same per-cell counts and the same even spread that are not the Atlas. Proved.
- **Address.** blake3:d97353491d1c9b7e6a353d192e80e36932365fd6501614ed8f012f078f5897b5, computed in integers from the table of inner products alone.
- **Computed, not proved.** The 9,216 symmetries and the uniqueness of the canonical form.
- **An exact layer on the 96 cells** was built in a separate session: 263 theorems, re-proved independently here. It is a toy with fixed weights.

## 4. Method

- **Integers.** The GPT-2 tests ran on an engine with no floating point. It picks the same next token as the float model on 120 of 120 prompts. Floating point was used, and declared, for three things: listing candidate facts, the scale test, and training the small networks of the controlled test.
- **Sealing.** Each design, script and rule set was addressed by BLAKE3 before its run. Rules are LexLean modules with properties proved for every input. Results modules hold raw counts; the kernel computes the verdicts.
- **Nulls.** Every Atlas condition ran beside a decoy of the same size, and usually beside a turned copy, a random code and a fitted code.
- **Planted checks.** Each new test was first run on made-up data with Atlas structure planted, to confirm it can see the structure when it is there.

## 5. The configuration question

The first test asked whether 48 of a model's states match the Atlas's table of inner products better than null tables do. Measured.

| Null family | GPT-2 small, ahead | GPT-2 medium, ahead |
| --- | --- | --- |
| Random tables of the same census | 0 of 200 | 0 of 200 |
| Near copies of the Atlas table, and the decoy | 17 of 201 | 1 of 201 |

"Ahead" counts nulls that fit at least as well as the Atlas. GPT-2 medium was the only result of the study that was not flat, and a control on structureless data came back clean. The sealed rule gave inconclusive.

The replication added a third null family, 200 highly symmetric tables that are not the Atlas, and three larger models. Measured; verdict proved from the counts (`the_verdict_of_the_configuration_replication`).

| Model | Symmetric tables ahead | Random tables ahead | Near copies ahead | By the rule |
| --- | --- | --- | --- | --- |
| SmolLM2-1.7B | 75 of 200 | 0 of 200 | 5 of 201 | Ordinary |
| Qwen2.5-1.5B | 103 of 200 | 14 of 200 | 146 of 201 | Ordinary |
| StableLM 2 1.6B | 66 of 200 | 0 of 200 | 11 of 201 | Ordinary |
| GPT-2 medium (description) | 70 of 200 | 0 of 200 | 1 of 201 | Ordinary |
| GPT-2 small (description) | 57 of 200 | 0 of 200 | 17 of 201 | Ordinary |

All three new models are ordinary, so the replication is refuted. The reading is the same in all five models: a table as symmetric as the Atlas's, but not the Atlas, fits the states as well as the Atlas does in a quarter to a half of cases. The GPT-2 medium result was real as a measurement and is explained by symmetry: the Atlas table beats near copies of itself because rewiring breaks its symmetry, and other symmetric tables do as well.

## 6. The controlled test

Small networks invent an 8-number code for 96 objects. The table enters only through the task. Six groups per condition, each from its own seed; run twice. Measured.

| | Atlas, first run | Decoy, first run | Atlas, fresh seeds | Decoy, fresh seeds |
| --- | --- | --- | --- | --- |
| Fidelity to own table, per 1000 | 778 to 845 | 647 to 791 | 604 to 772 | 693 to 812 |
| Transfer between groups, per 1000 of ceiling | 948 to 979 | 775 to 882 | 682 to 840 | 846 to 948 |

- Structure put in comes out, for both tables. Separately trained groups understand each other through one rotation and scale.
- The Atlas is not special. It led on transfer in all 36 comparisons in the first run and trailed in all 36 on fresh seeds.

## 7. Errors of mine that the method caught

- A statistic that treated six groups of one run as independent. They are scored against each other and move together. The replication exposed it.
- A filter in the first scale test that left 103 shared facts, so the run measured nothing.
- A first search setting in the configuration test that could not tell a planted Atlas from its near copies. The planted check exposed it before any model was scored.
- A hand-typed constant in the integer engine, caught by an integer self-test.

## 8. Limits

- Interpretable Atlas results on real models are from GPT-2 small and medium only.
- Samples are small: intervals of about seven to ten points on the swap tests.
- The GPT-2 code tests sit near the output, because earlier layers did not transfer at all.
- At the scale where Plato's Key found its effect, the gate did not open here, so there is no evidence either way from this machine.
- One decoy throughout.
- A separate session reported a modest gain from the E8 lattice for storing weights at 2 to 2.5 bits. I did not check it.

## 9. What is left

- **The one test that could still change the verdict.** A hub test on models of 1.5 billion parameters or more, on a GPU, with several thousand shared facts and the decoy as the hub's null. Designed in [ATLAS-PROGRAMME.md](ATLAS-PROGRAMME.md); not runnable here.
- **Dropped here.** Round 3 on GPT-2 medium and five scale-test directions: they need models that were deleted to free the disk, and they would confirm what other runs already show.

## 10. What held up

- The verified object and its addresses.
- The integer-only engine: a real model with no floating point, deterministic.
- The method: rules proved first, designs sealed, verdicts computed by the kernel from counts.

The aim behind the thesis was a universal, lossless, self-verifying coordinate system for information. For data, content addressing and the verified object already serve it. Whether that aim needs LLMs to be projections of the Atlas, or whether that was one proposed route, is the open strategic question.

## Where everything is

| Topic | Document |
| --- | --- |
| Source audit, the toy theorems, the first experiment | REPORT.md |
| The object described from its own invariants | ATLAS-SELF-DESCRIPTION.md |
| Code, configuration and block tests | ATLAS-APPLIED-RESULTS.md |
| The integer engine | INTEGER-LLM.md, intengine/README.md |
| Round 2, round 3, structure tests, replication | ROUND2-DESIGN.md, ROUND3-DESIGN.md, STRUCTURE-DESIGN.md, CONFIG-REPLICATION-DESIGN.md |
| Scale test | SCALE-TEST-DESIGN.md, SCALE-TEST-RESULT.md, SCALE-TEST-2-DESIGN.md |
| The three phases and the controlled test | ATLAS-PROGRAMME.md, PHASE2-RESULT.md, PODS-REPLICATION.md |
| Tables for anyone testing the Atlas | handoff/atlas-tables.json |
