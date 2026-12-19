![Atlas Core — unified Atlas research](assets/readme-banner.webp)

# atlas-core

A research repository linking 96 byte classes, graph vertices and E8 roots into one formally specified Atlas object.

**Status:** The formal finite-object results are kernel-checked in the recorded model. The language-model hypothesis is not supported by the recorded experiments; several sharpened forms were refuted. The [final report](FINAL-REPORT.md) records the later results and [paused-work record](PAUSED.md) records the stop. This is not a released language model or a demonstrated general theory of LLMs.

**Archived.** This repository accepts no further changes. The reference Atlas model lives in LexLean at [`examples/uor-atlas`](https://github.com/UOR-Foundation/lexlean/tree/main/examples/uor-atlas), the complete Atlas proof graph that LexLean's example check verifies on every run. The Prism app, the 167-theorem model and the experiment records here stay readable. The decision is recorded in the [organization decision log](https://github.com/UOR-Foundation/.github/blob/main/toc/decisions.md).

[Verify the formal model](#verify-it-yourself) · [Repository map](#what-is-here) · [Final results](FINAL-REPORT.md) · [Historical note](#the-note) · [Provenance](#provenance)

## Verify it yourself

From a local checkout, use Node.js 22 or later. `npx` may fetch the pinned package if it is not cached; this check is for the formal model and does not restart the language-model experiments.

```bash
cd prism-init/atlas-claim
npx prism-code@0.11.8 check --json
```

The recorded final report states 167 theorems. A successful check should report the declared and proved totals; record the actual output rather than assuming that the historical count still holds. `npx prism-code@0.11.8 build --json` then `verify --json` rebuild the holo and replay it.

## What is here

- `prism-init/atlas-claim/`: the Prism app. The LexLean model is in `app/src/`:
  `E8.lex.tex` (the instance), `Bridge.lex.tex`, `Classes.lex.tex`, `Equivariant.lex.tex` (the unified object and its symmetries),
  `Atlas.lex.tex` (a toy definition of projection), `Limits.lex.tex`, `Verdict.lex.tex` (the sealed rules for the experiment).
- `atlas-core.json`: the 96 cells, each with its structural coordinate and the BLAKE3 address of that record.
- [`REPORT.md`](REPORT.md): the initial report, including the failed replication gate.
- [`FINAL-REPORT.md`](FINAL-REPORT.md): the later results, negative findings and final verdicts.
- [`PAUSED.md`](PAUSED.md): explicit stop, dropped runs and resource constraints.
- `work/scripts/`: the generators. Each simulates its theorems in Python before writing the LexLean source, and the searches that found the maps.
- `work/`: verification records and content addresses.
- `phase4/`: language-model experiment scripts; consult the final report for measured outcomes and dropped runs.

## The note

The following is the historical initial note, not the current experiment verdict. Its theorem counts, addresses, ongoing-work statements and open questions describe that checkpoint; see [FINAL-REPORT.md](FINAL-REPORT.md) for superseding results.

**Summary.** Several UOR sources use the name "Atlas" for different objects. Three of them are now joined in one structure whose properties are proved by Lean's kernel (LexLean 1.2 through `prism-code` 0.11.8; 53 theorems; `check`, `build` and `verify` pass). This note records what is joined, what is not, and where each repository fits, so later work can cite one object.

**The unified object: 96 cells.** Each cell is at once

- a byte class (scope below 4, modality below 3, context below 8; index 24h + 8d + l), as in `f1` `F1Square/Square/AtlasClasses.lean`;
- a vertex of the 96-vertex label graph (five bits and one three-valued coordinate, 256 edges), as in `atlas-embeddings` `src/atlas/mod.rs`;
- a root of E8, one of the 96 roots of the 48-class instance (four D4 blocks), as in `lexlean` `examples/uor-atlas` and `afflom/atlas-explorer`.

**Proved about it.**

- The three descriptions are in one-to-one correspondence.
- Every one of the 256 graph edges goes to a pair of roots with inner product -1.
- The scope rotation (order 4) and the context rotation (order 8) preserve every inner product among the 96 roots, so they act as E8 symmetries of the instance.
- Negation in E8 is the context rotation applied four times.
- The belt address (48 pages of 256 bytes) is a lossless coordinate for exactly 12,288 cells.

**Not established. Please do not cite the object for these.**

- That any trained language model is a projection of the Atlas. Experiments are in progress; there is no result.
- A topology on the Atlas. No source defines one.
- Uniqueness. 4,608 pairs of symmetries admit such a correspondence; whether they are one solution up to symmetry is open.
- The modality reflection. Read as d to 2 - d it is a symmetry of the graph and provably not of E8. The specification's reflection is probably a different map.
- A theorem connecting the 12,288-cell belt to the E8 instance.
- The original `examples/uor-atlas` proof graph was being re-checked by Lean at the time of writing (60 of 86 modules, no failures). The statements above do not depend on it, except the instance's symmetry count, which was computed independently as 9,216 = 2 x 4,608.

**Where each repository fits.**

| Repository | Its Atlas | Relation to the unified object |
| --- | --- | --- |
| `UOR-Foundation/lexlean` (`examples/uor-atlas`) | 48 of E8's 120 root classes | The instance the cells map onto. |
| `afflom/atlas-explorer` | The same, as an interactive page | Source of the instance data used. |
| `UOR-Foundation/f1` | Byte classes and the 12,288 belt | The class index and the transforms. |
| `atlas-embeddings` (archived) | 96-vertex label graph | The graph. Its hard-coded embedding table sends 52 of 256 edges to inner product -1 under the orderings in its source (reconstructed, not by running its code); the unified object uses a different, checked map. |
| `UOR-Foundation/atlas-12288` (archived) | 48 pages, 256 bytes, 96 classes | Same parameters as the belt. Contains no theorems. |
| `UOR-Foundation/uor-matmul` | Parameter instance (q, T, O) = (4, 3, 8) | Same parameters. Cites TF1 and `UorMatMul.lean`, which are not published. |
| `UOR-Foundation/uor-r4` | Uses E8 and the Atlas in language-model experiments | Its recorded results on language models are mixed, leaning negative. |

**Two documents are needed and unpublished:** `uor-atlas.md` (the specification `f1` quotes by section) and TF1, "Formalization of the Transformer over the UOR Atlas".

**Content addresses (BLAKE3).**

- The 96-cell object: `blake3:b5f1bc9228d25eb73fa62cfc62ff656a31d95f10ac3b542afdb440b863535b47`
- The holo carrying the model and all proofs: `blake3:729f035f84ad17cc56cb8563ea122b68048afbe323942c8f7ef490f3c7342363`



## Cross-references

One issue in each open source repository records how it fits:

- https://github.com/UOR-Foundation/lexlean/issues/641
- https://github.com/UOR-Foundation/f1/issues/8
- https://github.com/UOR-Foundation/uor-matmul/issues/46
- https://github.com/UOR-Foundation/uor-r4/issues/4368
- https://github.com/Hologram-Technologies/prism-hologram-ai/issues/174
- https://github.com/afflom/atlas-explorer/issues/1
- https://github.com/afflom/UOR-Atlas-UTQC/issues/1

`atlas-12288`, `atlas-embeddings` and `research` are archived and read-only, so they carry no note.

## Provenance

Produced in an agent session (Claude Code) for the UOR Foundation, 2026-11-28. Source repositories were read, not modified. The files under `prism-init/atlas-claim/` that come from the Prism template keep the template's licences. Everything else is under the [Apache License 2.0](LICENSE), chosen by its author, Kevin Knapp, on 2026-12-18.
