# Replication of the configuration result: design

2026-11-30, local. Sealed before any state was scored against the new null family and before any state of the three larger models was scored at all. Test: [config_replication.py](intengine/config_replication.py).

## What is being replicated

In the first test ([section 8 of the results](ATLAS-APPLIED-RESULTS.md)) the Atlas's table of inner products fitted GPT-2 medium's states better than 200 of its 201 near copies, and GPT-2 small's better than 184 of 201. By the sealed rule that was inconclusive. It is the only result of the study that is not flat.

## What was checked after seeing it

A control on made-up data with no structure, 200 nulls per family ([structure-plain-200.json](work/structure-plain-200.json)): 92 of 200 random tables and 127 of 201 near copies did as well as the Atlas or better. So the search does not favour the Atlas table by itself.

That control does not rule out a second explanation: a highly symmetric table may fit real, clustered states better than a rewired one, whether or not it is the Atlas. The replication is built to separate these.

## Two changes

1. **A third null family: symmetric tables that are not the Atlas.** 200 graphs on 48 points with 20 links each, in which all points are alike, built from a commutative group of order 48 and a random symmetric set of 20 steps. If these do as well as the Atlas, the signal is about symmetry, not about the Atlas.
2. **Three new models.** SmolLM2-1.7B, Qwen2.5-1.5B and StableLM 2 1.6B, using the keys the scale test saves: the facts each model knows, at the lowest saved layer, a sample of 250 drawn with a fixed seed. No new model runs. Those keys are floating-point; each number is rounded once to a multiple of 1/4096 and the test itself is in integers.

Everything else is the first test's code, loaded from its file unchanged: the table, the score, the search and its fixed stream of proposals.

## Judging, fixed now

Per model, with the proved definitions of `StructureRules.lex.tex`:

- **Supports**: fewer than 1 in 100 nulls ahead in each of the three families.
- **Ordinary**: at least 1 in 10 ahead in any family.

Over the three new models, with the verdict function of `CodeRules.lex.tex`: supported if at least two support; refuted if all three are ordinary; otherwise inconclusive.

GPT-2 small and medium are rerun with the third family and reported as description only. Their first two families were already seen, so they cannot count as replication.

## Differences from the first test that a reader should weigh

- The new models' states are keys at the last token of the subject, at 22 to 38 percent of depth. The GPT-2 states were at the last position of the prompt, near the top. A table present at one site need not be present at the other.
- The search is a heuristic. On planted data it ranks the Atlas first against all three families (0 of 8, 0 of 8, 0 of 9 ahead); on structureless data it does not (4 of 8, 3 of 8, 8 of 9).

## Expectation, before the run

I expect the third family to explain part of the GPT-2 medium signal, and the three new models to come out between or ordinary. I hold this loosely: the control already surprised me once.

## If it is supported

Then, by the rule fixed earlier, the symmetry test (Q6) becomes runnable, and the result needs a larger machine and more models before it is called a finding.
