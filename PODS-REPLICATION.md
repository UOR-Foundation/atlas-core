# Pod test: replication on fresh seeds

2026-12-01. Written after the first sealed run and before the replication run.

## Why

In the first run ([pods-atlas.json](work/pods-atlas.json), [pods-decoy.json](work/pods-decoy.json)) the sealed rule gave ordinary, because on fidelity the decoy did at least as well in 6 of 36 comparisons. On transfer, though, every Atlas group beat every decoy group: R of 948 to 979 against 775 to 882, 0 of 36 ahead. The sealed rule asked for both measures, so it does not credit this. I am not changing that verdict. A separation this clean on one measure is a new hypothesis, and a new hypothesis needs new data.

## Hypothesis, fixed now

Codes trained on the Atlas's table transfer between separately trained groups better than codes trained on the decoy's table.

## Test

The same script, unchanged, with every seed shifted by 500 ([atlas_pods_rep.py](pods/atlas_pods_rep.py)). Six new groups per condition.

## Rule, fixed now

On transfer R only, over the 36 comparisons of a new Atlas group with a new decoy group: supported if the decoy is ahead in 0; ordinary if in 4 or more; otherwise inconclusive. Fidelity is reported as description.

## Limits known in advance

- There is one decoy. A lead over it may be about that decoy, not about the Atlas. The sharper null is a table as uniform as the Atlas's that is not the Atlas; none is built yet.
- The mechanism is unknown. Both tables are inner products of 96 evenly spread vectors in 8 dimensions, so both can be realised exactly at this channel width.
- Six groups per condition.
