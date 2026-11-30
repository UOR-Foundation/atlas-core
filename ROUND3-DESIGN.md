# Round 3 of the code test: design

2026-11-30, local. Not yet sealed and not yet run. Script: [code_test3.py](intengine/code_test3.py). Alignment: [align.py](intengine/align.py).

## Why a third round

Round 2 used every code in the basis the model's state happens to be stored in. The claim under test allows the model its own basis. So round 2 refuted "the Atlas, as stored, is a better code", not "the Atlas, suitably turned, is a better code". Round 3 tests the second.

## The one change: each code is turned to fit the model, exactly

- The state is cut into chunks of 8 numbers, as before. In each chunk the 96 code vectors are turned by a rotation fitted to the model's states.
- The rotation is exactly orthogonal. It is an integer matrix N with an integer D such that N times its transpose equals D squared times the identity. The script checks this identity for every chunk, in whole numbers.
- It is built by a greedy search over a fixed menu of exact moves: plane rotations with cosine and sine (3/5, 4/5) or (5/13, 12/13), quarter turns, and single-axis flips. At most 16 moves; D at most 2^19.
- The search maximises what one stage of nearest-cell coding keeps of the fitting states. Candidates are compared as exact fractions.
- It is fitted on the fitting part of each split. The swaps come from other subjects.

## Conditions

| Condition | Round 2 | Round 3 |
| --- | --- | --- |
| Own state, scrambled state | As is | Unchanged |
| Atlas | Stored basis | Turned by the search |
| Decoy | Stored basis | Turned by the same search |
| Random code | Stored basis | Turned by the same search |
| Turned Atlas | Fixed turned position, no fitting | Unchanged. Now it is the "Atlas without alignment" baseline |
| Fitted code | Fitted to the states | Unchanged |

The decoy comparison is the one that speaks to the Atlas: both get the same search, so any lead is the Atlas's own. The comparison with the unfitted Atlas says whether alignment matters at all.

## What stays the same

Integers only. The integer engine. Last-position swap. Block and stage count chosen on the selection half exactly as in round 2, and recorded by address before the test half is touched. The rules file `CodeRules.lex.tex`, unchanged. Counts in, verdict out, computed by Lean's kernel.

## Two additions that address round 2's limits

- **More swaps.** 240 for GPT-2 small and 150 for medium, double round 2. Intervals narrow from about ten points to about seven.
- **A finer second measure, description only.** For each code, the exact squared distance between each test state and its coded form, summed. It uses every chunk of every state, so it can show a small difference that hit counts cannot. It does not enter the verdict.

## Evidence that the test can see an Atlas if one is there

[test_align.py](intengine/test_align.py), on made-up data, run before any model:

| Data | Atlas, turned | Decoy, turned | Atlas, as stored |
| --- | --- | --- | --- |
| Atlas cells under a hidden rotation, plus noise | 108 left over per 1000 | 326 | 368 |
| No structure | 377 | 378 | 389 |

So a planted Atlas is found and separated from the decoy, and without structure the two tie.

## Smoke test, declared

Before sealing, the script was run once end to end on GPT-2 small with 90 candidates and 12 swaps, to check that it works ([code3-smoke.json](work/code3-smoke.json)). These are real measurements on subjects the full run will also use, so they are stated here and are not part of the result.

- Hits of 12: own state 9, scrambled 0, Atlas 6, decoy 5, unfitted Atlas 5, random 6, fitted 7. Too few to read.
- Left over per 1000, three splits: Atlas 312, 273, 270; decoy 317, 279, 274; random 319, 276, 278; unfitted Atlas 368, 374, 370.
- Reading: alignment helps every code by about the same amount. The Atlas is ahead of the decoy by about half a point of 100 in each split, which is far below the five-point margin.

## What can come out

- Atlas at least five points ahead of the turned decoy, the unfitted Atlas, the turned random code and the fitted code, in both models: supported.
- Atlas not ahead of the turned decoy or the unfitted Atlas in either: refuted again, now with alignment allowed.
- Gate closed in a model: not interpreted.
- Anything between: inconclusive.

My expectation, stated before the run: no difference. On data with no Atlas structure the two codes tie, and round 2 gave no sign of such structure.

## Limits known in advance

- The search covers a coarse, finite set of rotations, and only within each chunk. It does not mix chunks. A rotation of the whole state cannot be fitted from about 60 states without overfitting any code.
- The planted test uses rotations from the same menu. A hidden rotation far from the menu would be found less well.
- The blocks will again be late, since earlier blocks do not transfer.
- The three splits share subjects, so their swaps are not fully independent.
- Still GPT-2 only.

## Cost

About two hours for small and seven to eight for medium, on this machine, unattended.

## Sealing

Before the run: BLAKE3 addresses of this design, the script, the alignment module, the engine, the rules, the inputs and the candidate lists, with zero measurements. Each fitted rotation is recorded by address.
