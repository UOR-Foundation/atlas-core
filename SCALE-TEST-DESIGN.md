# The scale test: design

2026-11-30, local. Script: [scale_test.py](phase4/scale_test.py), runner [run_scale.sh](phase4/run_scale.sh). Sealed before any run on the three models. It starts by itself once the downloads are complete and round 3 and the structure tests have freed the memory.

## Purpose

One test at the scale where Plato's Key reports a shared space, to settle whether the Atlas does anything there. Every Atlas result so far is on GPT-2, where the shared space itself was never shown.

## What already happened at this scale

The first experiment (REPORT.md) used Qwen2.5-1.5B, SmolLM2-1.7B and GPT-2 medium. Rotation transfer was 21 to 29 percent in five of six directions, against controls of 3 to 16 percent. The gate needed ten times the control and failed. The cause was the setup: 35 to 84 swaps per seed, first-token scoring, and relations with a handful of possible answers, so a random patch often hit by chance.

So this is a second attempt at the same scale with those faults fixed. It can fail again. If it does, the answer is that this laptop cannot carry the question.

## Changes that should let the gate open

| Fault in the first run | Fix |
| --- | --- |
| Relations with few answers (continents, languages, sports) | Keep only relations with at least 20 different answers among the facts a model knows |
| 35 to 84 swaps per seed | Up to 300 swaps per direction: 75 per seed, 4 seeds |
| One random rotation as control | A pool of 20 random rotations, used in turn across the swaps |
| Keys recomputed each time | Keys saved once, by address; later tests need no new forward passes |
| GPT-2 medium in the set | Three models of 1.5 billion parameters or more, from different families |

## Fixed details

- At most 250 facts per relation, sampled with seed 0. A fact is known if the model's next token is the first token of the answer.
- Layers at 22 to 38 percent of depth, every second one; the pair is chosen once per direction, on the validation swaps of seed 0.
- A seed is skipped if fewer than 100 training facts or 5 test facts remain.
- Also recorded, as description only: the recipient's own key for the donor fact, and what each code leaves over.

## Smoke test, declared

The script was run once on GPT-2 small and GPT-2 medium with tiny settings, to check the mechanics ([scale-smoke2](work/scale-smoke2/small-to-medium.jsonl)): 4 swaps. Those models are not in the test. Nothing was run on the three test models before sealing.

## Models

| Model | Size on disk | Status |
| --- | --- | --- |
| SmolLM2-1.7B | 3.2 GB | Already here |
| Qwen2.5-1.5B | about 3.1 GB | Needs downloading again from huggingface.co |
| StableLM 2 1.6B | about 3.3 GB | Needs downloading from huggingface.co |

Free disk now: 16 GB.

## Arithmetic

Floating point, for this test only, declared as an instrument. The integer engine runs GPT-2 only. Every verdict still goes through Lean's kernel from whole-number counts.

## The Atlas question

After a donor's key is rotated into the recipient's space, it is replaced by a code of it, in chunks of 8 numbers, one stage.

| Condition | Role in the sealed rules |
| --- | --- |
| Rotated key, uncoded | The ceiling (the gate needs 30 percent) |
| Random rotation, mean of 20 | The control (the gate needs it under a tenth of the ceiling) |
| Atlas, each chunk turned to fit by a full rotation | Under test |
| Decoy, turned the same way | Null |
| Atlas in a fixed turned position, not fitted | Null: does alignment matter |
| Random code, turned the same way | Null |
| Code fitted to the keys | Null |

With floats allowed, the per-chunk alignment is a full fitted rotation, not the coarse menu of round 3. That is the strongest fair form of the claim.

## Judging

The rules file `CodeRules.lex.tex`, unchanged since its seal. Each direction between two models counts as one unit. Supported needs the Atlas five points ahead of all four nulls in at least two directions. Refuted needs every direction with an open gate to show no lead over the decoy and the unfitted Atlas.

## Stopping rule, agreed in advance

- Gate opens and the Atlas ties the decoy: the LLM form of the thesis is refuted at every scale tested, and testing it stops.
- Gate opens and the Atlas leads: supported at this scale; replicate on larger models before anything else.
- Gate does not open: no verdict; the question needs a machine with a real GPU.

## Cost

Roughly six to ten hours on this laptop's CPU, unattended.
