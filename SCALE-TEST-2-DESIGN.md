# The scale test, second attempt: design

2026-11-30, local. Written after the first sealed run gave no verdict ([SCALE-TEST-RESULT.md](SCALE-TEST-RESULT.md)). Sealed before any run of this script on the three models.

## What is changed, and only this

| | First attempt | Second attempt |
| --- | --- | --- |
| Facts | At most 250 per relation (3,788) | Every fact in the file (9,646) |
| Relations kept for a direction | At least 20 different answers among shared facts | At least 10 |

Everything else is the first design, unchanged: [SCALE-TEST-DESIGN.md](SCALE-TEST-DESIGN.md). The script [scale_test2.py](phase4/scale_test2.py) differs from the first in those two numbers. Rules: `CodeRules.lex.tex`, unchanged.

## What I knew when choosing these numbers

Declared, because it weakens the preregistration:

- The first run's fact counts: SmolLM2-1.7B knows 967 of 3,788, Qwen2.5-1.5B 952, both 684, and the count per relation with its number of different answers.
- The first run's layer-selection hits: 0 or 1 of 21, from a rotation fitted on 61 facts.
- No swap of the test proper was ever run, so no result about the Atlas or any code was seen.

The numbers were chosen to get enough training facts, not to favour any code. Chance hits in relations with fewer answers are caught by the scrambled control, which the gate already requires to stay under a tenth of the transfer rate.

## Expectation, before the run

About 700 to 800 shared facts per pair and 400 to 500 for training. The gate needs 30 percent transfer. The first experiment here reached 21 to 29 percent with a few hundred facts, and the published result used several thousand. I expect the gate to stay closed. If it opens, I expect no lead for the Atlas over the decoy.

## Stopping rule, unchanged

- Gate opens and the Atlas ties the decoy: the LLM form of the thesis is refuted at every scale tested, and testing stops.
- Gate opens and the Atlas leads: supported at this scale; replicate on larger models.
- Gate does not open: no verdict; the question needs more shared facts and a machine with a real GPU. No third attempt on this laptop.

## Order of work

The structure tests on GPT-2 medium run first (they are short), then this test, then round 3 on GPT-2 medium.
