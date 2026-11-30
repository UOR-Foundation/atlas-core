# Applying the Atlas to the LLM question: results of the round

2026-11-29, local. Brief: [ATLAS-APPLIED.txt](ATLAS-APPLIED.txt). Integers only: every computation and every model run in this round used integer arithmetic, with two stated exceptions (a candidate-finding tool and a measuring instrument, both marked below).

Status words: **Proved** means Lean's kernel accepted it in this run. **Computed** means an integer-only script produced it. **Measured** means it came from running a model. App after round 2 (2026-11-30): 120 of 120 theorems; `check`, `build`, `verify` exit 0; holo `blake3:78af0b70884c184bfa6f08809cf13bdf948c2df3873606bd0976d187d834c9a4`. Sections 1 to 6 describe round 1 as written on 2026-11-29; section 7 is round 2 and supersedes the answer in section 1.

## 1. Answer

Still unmeasured, in all three senses. The formal questions are answered. The first empirical question, whether a model's own state can be moved at all in a way the test can see, came out no on the models this machine can run in integers, so by the sealed rules the code hypothesis is not interpreted and the configuration and symmetry hypotheses were not run. Where the Atlas code was compared with codes of the same size, it did no better than they did. That comparison is uninterpreted by rule and is reported as counts only.

## 2. The hypothesis as sealed, before results

Rules: [CodeRules.lex.tex](prism-init/atlas-claim/app/src/CodeRules.lex.tex), `blake3:ac3b3210d26f948f9df5df36f2b867c948cd972a13c3db30bf5cfc18e7c5dfc5`, sealed 2026-11-28 21:29 with zero measurements. Still the same file.

- A model counts only if its own state transfers in at least 30 percent of swaps and a scrambled state transfers in under a tenth of that.
- The Atlas code beats another code only if it is at least five points ahead.
- Support needs two models in which the Atlas beats the decoy, a turned copy, a random code and a fitted code.
- Refutation needs every counted model to show no advantage over both the decoy and the turned copy.
- Fewer than two counted models: not interpreted.

Proved about the rules, for every input: `more_hits_never_lose_a_comparison`, `beating_means_at_least_five_points_ahead`, `a_model_cannot_both_support_and_be_empty`, `fewer_than_two_open_models_means_not_interpreted`, `support_needs_two_supporting_models`, `refutation_needs_every_open_model_empty`, `a_model_with_no_self_swap_never_opens_its_gate`.

Run seal: [code-test-seal.json](work/code-test-seal.json), 2026-11-28 22:24, with the test script, the engine, the inputs and the candidate lists by address.

## 3. Formal questions

**Q1. A decoy exists.** Proved.
- `the_decoy_has_the_census_and_frame_of_the_atlas`: another set of 96 vectors with the same census (1, 20, 54, 20, 1) and the same tight frame.
- `the_decoy_is_not_the_atlas_its_cells_are_not_all_alike`: a neighbour count is 168 at every Atlas cell and takes the values 162 and 172 in the decoy.
- Consequence: the census does not define the Atlas. Its uniformity does.

**Q2. Atlas symmetry is empty in 8 dimensions.** Computed exactly, not proved.
- The only maps of 8-dimensional space commuting with the four generators are multiples of the identity.
- Blocker: needs the rank of a signed linear system, which the app cannot express in practice.
- In the action on the 96 cells there are exactly 11 kinds of pairs: `seen_from_one_cell_there_are_eleven_kinds_of_pairs` (proved). A kind is the inner product plus the pattern of shared blocks (computed).

**Q3. A class the claim can be a theorem about.** Proved.
- A layer whose weight depends only on the kind of the pair commutes with each generator: four theorems, `a_layer_weighted_by_kind_commutes_with_...`.
- `a_layer_that_reads_the_level_does_not_commute`: a layer using a chosen structure breaks the symmetry.
- A separate session is extending this to a full exact layer on the 96 cells. Its work is not finished and is not reported here.

**Q4, formal part.** Proved: `nearest_cell_coding_sends_every_cell_to_itself`.

## 4. Empirical questions

### The engine

The models were run on an integer-only GPT-2 engine built for this round ([intengine/README.md](intengine/README.md)). No float in the engine (source audit, and every array is 64-bit integer). Its stages are pinned to LexLean definitions on recorded inputs (7 theorems). It chooses the same next token as the float model on 120 of 120 prompts (measured with a float instrument, marked as such).

Change from the brief: the test uses each model's own states, with no rotation between models. A rotation between two models is a real-valued fit, and this round was to be integers only. So the question became: does a model still behave correctly when its own state is replaced by a code of it?

Float tool, declared: a float model first listed facts each model probably knows, to shorten the list. The integer engine alone decided which facts count as known, and confirmed all 201 for GPT-2 small.

### Q0. The gate did not open

GPT-2 small, 201 known facts, 120 swaps over three splits. Measured. Intervals are exact 95 percent intervals.

| Condition | Hits of 120 | Rate | Interval |
| --- | --- | --- | --- |
| The model's own state | 14 | 11.7% | 6.5% to 18.8% |
| Scrambled state | 0 | 0.0% | 0.0% to 3.0% |
| Atlas code | 12 | 10.0% | 5.3% to 16.8% |
| Decoy code | 11 | 9.2% | 4.7% to 15.8% |
| Turned Atlas | 11 | 9.2% | 4.7% to 15.8% |
| Random code | 10 | 8.3% | 4.1% to 14.8% |
| Fitted code | 10 | 8.3% | 4.1% to 14.8% |

- The gate needs the first row at 30 percent. Its whole interval lies below that.
- A layer scan on a separate half of the subjects, after the fact, shows this is not a matter of the block chosen: the own state transfers in 0 to 3 of 30 swaps at every block from 1 to 12 ([layer-scan-gpt2.json](work/layer-scan-gpt2.json)). The scan is protocol search, not part of the sealed test.
- With the float run of the first round also failing its gate, the finding is consistent: on models of this size, replacing one position's state rarely moves the answer.

### Q4. Verdict, computed by Lean's kernel

[CodeResults.lex.tex](prism-init/atlas-claim/app/src/CodeResults.lex.tex) holds only the raw counts.

- `model_0_gate_support_and_emptiness`: gate closed, not supporting, not counted as empty.
- `the_verdict_on_the_code_hypothesis`: 0 models counted; verdict: not interpreted.

GPT-2 medium was still running when this was written. It cannot change the verdict: with the small model's gate closed at most one model can count, and `fewer_than_two_open_models_means_not_interpreted` is proved. Its counts will be added as description.

### Q5, Q6, Q7. Not run

The brief says nothing is interpreted while the gate is closed, and to stop. Q6 could not use 8 dimensions in any case (Q2).

## 5. What the Atlas contributed that a null of the same size did not

On the measurements: nothing. Twelve hits for the Atlas, eleven for the decoy and for a turned copy, ten for a random code and for a fitted code, with intervals that overlap almost entirely. By rule these counts are not interpreted, and they should not be cited as evidence for or against.

One thing the counts do show, about the test and not about the Atlas: every two-stage code of 96 vectors kept nearly all of what the model's own state carried. At two stages the codes may be too fine to tell apart. A sharper test would use one stage.

## 6. The next experiment that would most change the verdict

A model in which the gate opens. Two ways to get one:

- Larger models. The published effect is on models of 1.5 billion parameters and up; the integer engine here runs GPT-2 only. That means either an integer engine for a larger architecture, or Hologram's engine with a way to write a hidden state.
- A stronger intervention on the same model: replace the state at every position of the subject, not one. That is a different sealed protocol, to be fixed before measuring.

Then the one-stage code test against the decoy, which is the plainest form of the claim.

## 7. Round 2 (2026-11-30): the gate opened, and the code hypothesis is refuted

**Answer.** By the sealed rules, applied by Lean's kernel to the raw counts: refuted, in the code sense. In both models the gate opened, and in neither was the Atlas code five points ahead of the decoy or of the turned copy. This supersedes "not interpreted" from round 1. It is a statement about one family of models (GPT-2) and one kind of test; the limits are listed below.

**What was sealed.** Design, script, engine, rules, inputs and candidate lists, by address, on 2026-11-29 11:27 with zero measurements ([code-test2-seal.json](work/code-test2-seal.json)). All ten sealed files were re-hashed after the run and are unchanged. Rules: the same `CodeRules.lex.tex` as round 1. Design: [ROUND2-DESIGN.md](ROUND2-DESIGN.md).

**What was chosen on the selection half, before the test half was touched.** Measured.

| | GPT-2 small | GPT-2 medium |
| --- | --- | --- |
| Own state transfers, by block | 0 of 30 at blocks 1 to 9; 7 at block 10; 21 at block 11 | 0 of 20 at blocks 3 to 15; 5 at block 18; 15 at block 21 |
| Block chosen | 11 of 12 | 21 of 24 |
| Stages chosen | 1 | 1 |
| Address of the choice | `blake3:1eac0407...06d45a7` | `blake3:3920f049...0321ad` |

**Counts on the test half.** Measured. Rates with exact 95 percent intervals ([round2_intervals.py](work/scripts/round2_intervals.py), exact fractions).

| Condition | Small, hits of 120 | Rate (interval) | Medium, hits of 75 | Rate (interval) |
| --- | --- | --- | --- | --- |
| The model's own state | 86 | 71.7% (62.7 to 79.5) | 49 | 65.3% (53.5 to 76.0) |
| Scrambled state | 0 | 0.0% (0.0 to 3.0) | 0 | 0.0% (0.0 to 4.8) |
| Atlas code | 44 | 36.7% (28.1 to 45.9) | 26 | 34.7% (24.0 to 46.5) |
| Decoy code | 49 | 40.8% (32.0 to 50.2) | 24 | 32.0% (21.7 to 43.8) |
| Turned Atlas | 42 | 35.0% (26.5 to 44.2) | 26 | 34.7% (24.0 to 46.5) |
| Random code | 38 | 31.7% (23.5 to 40.8) | 22 | 29.3% (19.4 to 41.0) |
| Fitted code | 44 | 36.7% (28.1 to 45.9) | 29 | 38.7% (27.6 to 50.6) |

**Verdict, proved from the counts** ([CodeResults.lex.tex](prism-init/atlas-claim/app/src/CodeResults.lex.tex); round 1's module is kept as [CodeResults-round1.lex.tex](work/CodeResults-round1.lex.tex)).
- `model_0_gate_support_and_emptiness`: gate open, not supporting, empty.
- `model_1_gate_support_and_emptiness`: gate open, not supporting, empty.
- `the_verdict_on_the_code_hypothesis`: 2 models counted, 0 supporting, 2 empty; verdict: refuted.

**What the counts show.**
- The test now works: a model's own state moves the answer in about two thirds of swaps, a scrambled one never.
- Any code of 96 vectors in 8-dimensional chunks, at one stage, keeps about half of that. Which 96 vectors hardly matters: Atlas, decoy, turned Atlas, random and fitted all land between 29 and 41 percent, inside each other's intervals.
- In the small model the decoy scored above the Atlas (49 against 44). In the medium model the Atlas tied its own turned copy (26 and 26).
- So what the Atlas code carries here is what any code of its size carries. Nothing specific to the Atlas was measured.

**Limits. A skeptical reader should weigh these.**
- The chosen blocks are late: 11 of 12 and 21 of 24. Before block 10 (small) and block 18 (medium) the own state does not transfer at all at the last position. The design said in advance that a late block makes the test say less, because the state there is close to the answer itself. It is not the final block in either model.
- Samples are small. With 120 and 75 swaps an interval is about nine to eleven points either side, so a true advantage of a few points could not be seen. The rule asks for five points observed; it was not observed, and in the small model the difference had the wrong sign.
- One family of models, one relation-swap task, one way of coding (nearest cell on consecutive 8-dimensional chunks, basis as stored). A code tied to a learned rotation of the state was not tested, because fitting one is not an integer operation.
- "Refuted" is the sealed rule's word for "no advantage in any counted model". It refutes the code hypothesis as sealed. It does not touch the formal results about the Atlas as an object.

**What would change it.** A larger model, or a test where the coding basis is aligned to the model by an exact, preregistered rule. Q5 to Q7 of the brief remain unrun; with the gate open they can now be interpreted.

## 8. Configuration, blocks and symmetry (Q5 to Q7), 2026-11-30

Design and rules sealed 10:52 before any model state was scored: [STRUCTURE-DESIGN.md](STRUCTURE-DESIGN.md), [structure-seal.json](work/structure-seal.json). Integers only. App after this section: 161 of 161 theorems; `build`, `verify`, `check` exit 0.

"Ahead" counts the nulls that score at least as well as the Atlas. Supported in a model needs fewer than 1 in 100 ahead in both families; ordinary means at least 1 in 10 ahead in either.

**Counts.** Measured.

| Question | Null family | GPT-2 small, ahead | GPT-2 medium, ahead |
| --- | --- | --- | --- |
| Q5 configuration | Random tables of the same census | 0 of 200 | 0 of 200 |
| Q5 configuration | Near copies of the Atlas table, and the decoy | 17 of 201 | 1 of 201 |
| Q7 blocks | Random splits of the same cells | 0 of 200 | 0 of 200 |
| Q7 blocks | Turned Atlases with their own scopes | 49 of 200 | 116 of 200 |

**Verdicts, proved from the counts** ([StructureResults.lex.tex](prism-init/atlas-claim/app/src/StructureResults.lex.tex)).
- `the_verdict_on_the_configuration_question`: one model supporting, none ordinary; verdict: inconclusive.
- `the_verdict_on_the_blocks_question`: both models ordinary; verdict: refuted.
- `whether_the_symmetry_test_runs`: it does not. Q6 was fixed to run only if the configuration came out supported.

**Reading.**
- Blocks: the forced scopes beat every random split, which shows only that scopes are geometrically coherent groups of cells. Turned copies of the Atlas do as well a quarter to a half of the time. The orientation carries nothing.
- Configuration: in GPT-2 medium the exact Atlas table fits the states better than 200 of its 201 near copies; in GPT-2 small, better than 184 of 201. In both models it beats the decoy's table. This is the one result in the whole study that is not flat.
- It is not yet evidence. A table with many symmetries has many equally good placements, so a search may find a good one more easily for the Atlas than for a rewired copy, whatever the data. On made-up data without structure the Atlas landed mid-pack, but with only 10 nulls. A control with 200 nulls on structureless data is running; if the Atlas ranks near the top there too, the signal is an artefact of the search.
- Even if it survives, the rule gives inconclusive, and two models with two questions make one result at 1 in 200 unsurprising by itself.

## Integer-only record

| Item | Status |
| --- | --- |
| Theorems | Exact by construction |
| Engine, code test, layer scan, exact intervals | No float: source audit on the engine and test; integer arrays throughout |
| Candidate-finding tool | Float, declared; it only shortens a list |
| Agreement measurement against the float model | Float instrument, declared |
| Canonical address of the Atlas | Recomputed with exact rank: unchanged |
| Symmetry count 9,216 | Candidates proposed with floats, each accepted by an exact integer test |
| Spectrum in the self-description | Float; not redone |
