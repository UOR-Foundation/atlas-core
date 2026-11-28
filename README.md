# atlas-core

One kernel-checked Atlas object that ties several UOR sources together.

Status: research in progress. The formal part is proved. The claim about language models is not established.

## Verify it yourself

Needs Node.js 22 or later. Nothing else is installed and nothing is sent anywhere.

```bash
cd prism-init/atlas-claim
npx prism-code@0.11.8 check --json
```

Expected: 110 theorems declared, 110 proved. `npx prism-code@0.11.8 build --json` then `verify --json` rebuild the holo and replay it.

## What is here

- `prism-init/atlas-claim/`: the Prism app. The LexLean model is in `app/src/`:
  `E8.lex.tex` (the instance), `Bridge.lex.tex`, `Classes.lex.tex`, `Equivariant.lex.tex` (the unified object and its symmetries),
  `Atlas.lex.tex` (a toy definition of projection), `Limits.lex.tex`, `Verdict.lex.tex` (the sealed rules for the experiment).
- `atlas-core.json`: the 96 cells, each with its structural coordinate and the BLAKE3 address of that record.
- `REPORT.md`: the full report, including what was checked and found negative.
- `work/scripts/`: the generators. Each simulates its theorems in Python before writing the LexLean source, and the searches that found the maps.
- `work/`: verification records and content addresses.
- `phase4/`: the script for the language-model experiment. No results yet.

## The note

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

Produced in an agent session (Claude Code) for the UOR Foundation, 2026-11-28. Source repositories were read, not modified. The files under `prism-init/atlas-claim/` that come from the Prism template keep the template's licences; no licence has been chosen yet for the rest.
