# The scale test: result of the first sealed run

2026-11-30, local. Design: [SCALE-TEST-DESIGN.md](SCALE-TEST-DESIGN.md), sealed 14:13. Run 15:59 to about 18:00, after a reboot at 15:54.

## Result

No verdict. The run produced no swaps, so nothing was measured about the Atlas or about the shared space. By the sealed rules, zero counted directions means not interpreted.

## Why

Two separate causes.

1. **Too few shared facts under the sealed filter.** This is a fault in my design. The filter kept only relations with at least 20 different answers among the facts both models know. Between SmolLM2-1.7B and Qwen2.5-1.5B that left 2 relations and 103 facts, so 61 for training. The design skips a seed with fewer than 100 training facts, so all four seeds were skipped in both directions. I set the filter without knowing how many facts would survive it.
2. **StableLM 2 1.6B did not load.** Its config and tokenizer load correctly. The weights failed to load at a time when free memory was about 1 to 2 GB, so memory is the likely cause; I have not confirmed it. Its four directions did not run.

## What the run did establish

Measured, on 3,788 facts (at most 250 per relation):

| | SmolLM2-1.7B | Qwen2.5-1.5B |
| --- | --- | --- |
| Facts known (first answer token correct) | 967 | 952 |
| Known by both | 684 | 684 |

Facts known by both, by relation, with the number of different answers:

| Relation | Both know | Different answers |
| --- | --- | --- |
| star_constellation | 123 | 14 |
| landmark_on_continent | 113 | 4 |
| product_by_company | 101 | 10 |
| person_plays_pro_sport | 100 | 5 |
| company_hq | 53 | 37 |
| landmark_in_country | 50 | 28 |
| 20 smaller relations | 144 | 1 to 18 each |

The only transfer numbers are from layer selection: 0 or 1 hit of 21 validation swaps, with a rotation fitted on 61 facts. That is too little training to mean anything.

## What I looked at after the run

The table above, and the validation hits. Any second attempt is designed with that knowledge, and must say so.

## Options

- **Stop here.** By the stopping rule this is the "gate does not open" branch in practice: no verdict, and the question needs a larger fact set and a machine that can hold the models comfortably.
- **One second attempt, newly sealed.** Use all 9,646 facts instead of 250 per relation, keep relations with at least 10 different answers, and let the scrambled control do the work of catching chance hits, as the rules already require. Rough estimate from the table: 700 to 800 shared facts, 400 to 500 for training. The published result used several thousand shared facts, and the first experiment here had a few hundred and reached 21 to 29 percent, below the 30 percent the gate needs. So my expectation is that the gate stays closed. Cost: about five hours, after the GPT-2 medium runs free the memory.
