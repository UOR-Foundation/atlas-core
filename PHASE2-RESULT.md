# Phase 2 result: the controlled test

2026-12-01, local. Design and rule: [ATLAS-PROGRAMME.md](ATLAS-PROGRAMME.md), sealed 01:00 before any Atlas or decoy run. Replication: [PODS-REPLICATION.md](PODS-REPLICATION.md), sealed 01:01 before its run. Verdicts computed by Lean's kernel from the counts ([PodResults.lex.tex](prism-init/atlas-claim/app/src/PodResults.lex.tex)); app at 165 of 165 theorems.

## Answer

Refuted, twice. The claim was that the Atlas's table is learned more faithfully and transfers better than the decoy's. In the first run the decoy did as well on fidelity. In the replication on fresh seeds the decoy did better on both measures.

## Counts

Six groups per condition. Fidelity and R are parts per 1000. Measured.

| | Atlas, first run | Decoy, first run | Atlas, replication | Decoy, replication |
| --- | --- | --- | --- | --- |
| Accuracy, groups at 50 percent or more | 6 of 6 | 6 of 6 | 6 of 6 | 6 of 6 |
| Fidelity to own table | 778 to 845 | 647 to 791 | 604 to 772 | 693 to 812 |
| Transfer R | 948 to 979 | 775 to 882 | 682 to 840 | 846 to 948 |
| Decoy ahead on fidelity | | 6 of 36 | | 29 of 36 |
| Decoy ahead on transfer | | 0 of 36 | | 36 of 36 |

Kernel verdicts: `the_verdict_of_the_first_pod_run`: refuted. `the_verdict_of_the_pod_replication`: refuted.

## What the two runs show together

- **Structure put in comes out.** In every group, of all four sets, the code learned the table it was trained on: accuracy near 100 percent, fidelity 600 to 850, and transfer between separately trained groups through one rotation and scale at 68 to 98 percent of the ceiling. That is the conditional reading, and it holds for the Atlas and the decoy alike.
- **The Atlas is not special.** In the first run it led on transfer in all 36 comparisons. In the replication it trailed in all 36. A lead that reverses with the seeds is not a property of the table.
- **A flaw in my statistic, found by the replication.** I treated the six groups of a run as six independent results. They are not: each group's transfer score is measured against the other five of the same run, so the six move together. One run is closer to one observation than to six. The clean 0 of 36 in the first run looked like strong evidence and was not. The unit to replicate is the run.
- **The agreement with the wrong table is near zero** (3 to 6 parts per 1000) only because the two tables label their objects independently. The 12 of 12 on "own table closer" says nothing more than that.

## Limits

- One decoy, six groups per run, two runs per condition, one channel width (8), one noise level.
- Training is in floating point, declared as an instrument. The measures are exact integer computations on codes rounded once.
- The test puts the Atlas's structure into the statistics by hand. It says nothing about whether natural data has it.

## What it changes

Phase 2 was the thesis's best case: the structure was supplied, the scale was small, and everything was controlled. The Atlas did not beat the decoy there. By the stopping rule, Phase 3 still decides, with the prior now against it.
