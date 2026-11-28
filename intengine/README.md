# Integer-only GPT-2 engine

Built 2026-11-28, local. A forward pass for GPT-2 in which no floating-point value is ever created.

## What it is

- [intgpt2.py](intgpt2.py): the engine. Reads the published GPT-2 weights as raw 32-bit patterns, turns them into fixed-point integers once (half to even), and runs the whole forward pass in 64-bit integers.
- [stages.py](stages.py): the inexact stages, each a stated integer function: rounding a shift, rounding a division, integer square root, exponential, hyperbolic tangent, activation.
- `Stages.lex.tex` in the Prism app: the same stages as LexLean definitions. These are the canonical reference.
- [run_checks.py](run_checks.py): audit, determinism, read and write-back, receipts.
- [compare_float.py](compare_float.py): the measuring instrument. It runs the float model in PyTorch to compare, so it uses floats by design. The engine does not.

Rules, taken from Hologram's engine and uor-matmul: accumulate every product exactly, round once, half to even; selection shares in units of 2^-30. Units: activations 2^-12, weights 2^-20, scores 2^-16.

## What is established, and how

| Claim | Status | Evidence |
| --- | --- | --- |
| No float in the engine | Checked | A source audit finds no float constant and no true division in `stages.py`, `intgpt2.py`, `run_checks.py`. Every array seen at run time is `int64`. The audit caught and removed two floats in the check script itself. |
| The stages are the LexLean definitions | Proved on recorded inputs | Seven theorems in `Stages.lex.tex`: Lean's kernel recomputes the engine's values from the LexLean definitions on about 200 inputs. Changing one expected value by 1 made the check fail. Outside those inputs the equality is untested. |
| The array forms equal the scalar forms | Tested | `stages.self_test`: thousands of random inputs per stage, exact integer equality. |
| The constants are the stated roundings | Checked with integers | ln 2, the square root of 2/pi, 0.044715 and 1e-5 are derived from integer bounds in the self-test. This caught a wrong hand-typed constant. |
| Deterministic | Tested | Two runs of each prompt give identical content addresses for the scores and the hidden state. |
| A hidden state can be read and written back | Tested | Writing the read state back at the same place leaves the scores bit-identical. |
| Sums stay inside 64 bits | Guarded | Every product sum is bounded before it is computed; the engine stops instead of wrapping. |
| It tracks the float model | Measured | On 120 prompts: the same next token 120 times, the same top five 120 times, largest score gap 0.072, median 0.026. |

App total: 117 of 117 theorems; `check`, `build`, `verify` exit 0.

## Addresses (BLAKE3)

- Integer weights of GPT-2 small: `985127dc9178fd6a15c22e9896b305b339705da6ebc217b3215a8eaa01675702`
- `stages.py`: `fd08ea0310e81a3d34f4814a2e4e911bddff8ed6c326309bf3a6428d4ed6f329`
- `intgpt2.py`: `b35dd183283a909781e33b3a05f76ae3b86bb339e159a292076aa3eb7e21c106`
- `Stages.lex.tex`: `52f2cb4ab3a66ad58c476c12ab6ab0f9c3fe9334e0452c376ca891fe66ea5b57`
- Holo with all proofs: `22d81043f3ecb72bb5f48e232b9a69b0d7ff8067a03af468dd8191a373a9c3bf`
- Per-prompt receipts: `work/int-receipts.json`

## Speed

1.4 to 3.2 seconds per pass on GPT-2 small for prompts of 5 to 11 tokens, on this CPU.

## Limits

- One architecture: GPT-2. Qwen, Llama and SmolLM use a different normalisation, activation and position scheme and need their own stages.
- It is a Route 2 engine: an integer model derived from the float one, rounded once per stage. It is not bit-equal to any float run, and is not meant to be.
- The engine as a whole is not proved equal to anything. What is proved is that its scalar stages agree with the LexLean definitions on recorded inputs. The composition (matrix products, attention, normalisation) is tested, not proved.
- The activation is defined to equal its asymptote beyond 8. That is part of this integer model's definition.
- Weights are rounded once to 2^-20. Most weights need that rounding.
- Hologram's engine was the reference for the rules but could not be built on this machine, so no cross-check against it was run.
