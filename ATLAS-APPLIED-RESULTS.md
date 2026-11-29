# Applying the Atlas to the LLM question: results of the round

2026-11-29, local. Brief: [ATLAS-APPLIED.txt](ATLAS-APPLIED.txt). Integers only: every computation and every model run in this round used integer arithmetic, with two stated exceptions (a candidate-finding tool and a measuring instrument, both marked below).

Status words: **Proved** means Lean's kernel accepted it in this run. **Computed** means an integer-only script produced it. **Measured** means it came from running a model. App: 119 of 119 theorems; `check`, `build`, `verify` exit 0; holo `blake3:0cd3eba7319588e8b59386bc2a548643488ed4319536e6adf3af646e95708fa6`.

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
