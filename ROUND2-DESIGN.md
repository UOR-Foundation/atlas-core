# Round 2 of the code test: design

2026-11-29, local. Not yet sealed and not yet run. Script: [code_test2.py](intengine/code_test2.py).

## Why a second round

In round 1 a model's own state, written at the last token of the subject, moved the answer in 11.7 percent of swaps. A scan showed the same at every block. The gate needs 30 percent, so nothing could be read. The fault is in the intervention, not in any code.

## What changes

| | Round 1 | Round 2 |
| --- | --- | --- |
| Where the state is taken and written | Last token of the subject | Last position of the prompt, the one that produces the answer |
| Block | Fixed by a rule in advance | Chosen on a selection half of the subjects: the first block where the own state transfers in at least half the swaps |
| Stages of coding | Two | Chosen on the selection half: the count (1, 2 or 3) at which the fitted code keeps about half of what the own state does |
| Data that sets the choices | None | The selection half only. The test half is used for nothing else |
| Rules | `CodeRules.lex.tex` | The same file, unchanged |

Three points about the design:

- The Atlas and the decoy are never looked at while choosing. Only the model's own state and the fitted code are. So the choices cannot favour the Atlas.
- The stage rule aims at the middle of the range on purpose. In round 1 every two-stage code kept nearly everything, so the codes could not be told apart. A setting where a code keeps about half leaves room for one code to do better or worse than another.
- The last position at a late block trivially determines the answer. The block rule takes the earliest block that works, to stay as far from that trivial case as the model allows. The chosen block will be reported; if it is the final block, the test says little.

## What stays the same

Integers only, on the integer engine. The same seven conditions: own state, scrambled state, Atlas, decoy, turned Atlas, random code, fitted code. The same five-point margin, the same gate, the same need for two models. Counts in, verdict out, computed by Lean's kernel.

## Models and cost

GPT-2 small and GPT-2 medium. About one hour for small. Medium is about 20 seconds per pass, so several hours, with a coarser block scan (every third block).

## What can come out

- Gate still closed in either model: not interpreted, and the conclusion is that GPT-2 on this engine cannot carry the test.
- Gate open in both, Atlas at least five points ahead of all four nulls in both: supported.
- Gate open in both, Atlas not ahead of the decoy or the turned copy in either: refuted, in the code sense.
- Anything between: inconclusive.

## Sealing

Before the run: the BLAKE3 addresses of this design, the script, the engine, the rules, the inputs and the candidate lists, with zero measurements. Each model's chosen block and stage count are written with their own address before its test half is touched.
