# Q5 to Q7 of the applied brief: design

2026-11-30, local. Written before any model state was scored. Tests: [structure_tests.py](intengine/structure_tests.py). Rules: [StructureRules.lex.tex](prism-init/atlas-claim/app/src/StructureRules.lex.tex).

## Where the brief stands

Q0 to Q4 are done: the gate opened in round 2, Q1 to Q3 are proved or computed, and the code hypothesis was refuted as sealed (round 3, with alignment, is running). Left: Q5 (configuration), Q6 (symmetry), Q7 (blocks). They use only what the object forces.

## Data

For each fact a model knows, its state at the last position after the block chosen in round 2 (block 11 of 12 for GPT-2 small, 21 of 24 for medium), from the integer engine, centred on the mean. No swaps are needed. Integers only.

## Q5. Is the Atlas's table of inner products present?

- The Atlas is 48 lines (a cell and its opposite). Two different lines have squared cosine 0 or 1/4, and each line has exactly 20 others at 1/4. So the table is a graph on 48 points with 20 links at each point.
- Score: the smallest total squared difference a fixed search finds between the table and the squared cosines of 48 chosen states. Lower is better.
- Nulls, each through the identical search with the identical stream of proposals:
  - Family one, 200 random graphs with 20 links at each point: same census, no structure.
  - Family two, 200 near copies of the Atlas graph (24 pairs of links rewired) and the decoy's graph: structure of the same kind, but not the Atlas.
- Family two is the sharp one. A clustered graph can beat random graphs just because states cluster by relation. Only the exact table beating its near copies says the Atlas is there.

## Q7. Do the forced blocks of 24 predict anything?

- Prediction, fixed now: two facts of the same relation fall in the same scope more often than two facts of different relations, when each 8-number chunk is sent to its nearest cell.
- Score: the difference of the two agreement rates, as an exact integer.
- Nulls:
  - Family one, 200 random splits of the same cells into four groups of 12 opposite pairs: does the forced split matter, given the code?
  - Family two, 200 Atlases turned by a random signed permutation of the axes, with their own scopes: does this orientation matter?
- The brief asks for the decoy's block systems. The decoy's cells are not all alike, so it has no forced blocks of 24 to compare with. The two families above replace it.

## Q6. Symmetry

In 8 dimensions the test is empty (Q2). In 96 dimensions it needs 96 directions in the model to act on, which is what Q5 looks for. Rule, fixed now and proved in the rules module: Q6 runs only if Q5 comes out supported. Otherwise it is reported as not run, with that reason.

## Judging

"Ahead" counts the nulls that score at least as well as the Atlas. Ties count against the Atlas.

- In one model, a question is **supported** if fewer than 1 in 100 nulls are ahead in both families.
- It is **ordinary** if at least 1 in 10 nulls are ahead in either family.
- Over the two models, by the same verdict function as the code test: supported in both gives supported; ordinary in both gives refuted; anything else is inconclusive.

Proved for all inputs: fewer nulls ahead never lose a place; above means fewer than one in a hundred ahead; a score cannot be both above and ordinary; a model cannot both support and be ordinary; with no nulls nothing is above. A planted defect in the rule was rejected by the check.

## Evidence that the tests can see structure if it is there

Made-up data, run before sealing ([structure-planted.json](work/structure-planted.json), [structure-plain.json](work/structure-plain.json)).

| Data | Q5 ahead, family one | Q5 ahead, family two | Q7 ahead, one | Q7 ahead, two |
| --- | --- | --- | --- | --- |
| Planted Atlas lines and scopes | 0 of 10 | 0 of 11 | 0 of 10 | 0 of 10 |
| No structure | 4 of 10 | 5 of 11 | 7 of 10 | 9 of 10 |

One setting was changed on the planted data, before any model data was scored: the first search (2 restarts of 15,000 proposals) could not tell a planted Atlas from its near copies (5 of 21 ahead). With 4 restarts of 100,000 it can. That setting is now fixed.

## Limits known in advance

- The search is a heuristic. It found the planted table, but a table hidden more weakly could be missed.
- About 200 to 250 states per model, at late blocks, from one task.
- Q7 uses the stored basis. Round 3 addresses alignment for the code; it is not repeated here.
- My expectation: ordinary on both questions.

## Sealing and order of work

Sealed by address before scoring: this design, the test script, the state-saving script, the rules module, the Atlas and decoy inputs, the candidate lists, and the saved states of GPT-2 small. The states of GPT-2 medium are saved by the sealed script after round 3 frees the memory; their address is recorded when written.
