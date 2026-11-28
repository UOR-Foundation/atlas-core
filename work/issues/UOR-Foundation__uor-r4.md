Several UOR sources use the name "Atlas" for different objects. Three of them are now joined in one structure whose properties are proved by Lean's kernel (LexLean 1.2 through `prism-code` 0.11.8; 53 theorems; `check`, `build` and `verify` pass). It is published at https://github.com/UOR-Foundation/atlas-core so later work can cite one object. This issue records how this repository fits.

**The unified object: 96 cells.** Each cell is at once

- a byte class (scope below 4, modality below 3, context below 8; index 24h + 8d + l), as in `UOR-Foundation/f1`;
- a vertex of the 96-vertex label graph (five bits and one three-valued coordinate, 256 edges), as in `atlas-embeddings`;
- one of the 96 roots of the 48-class E8 instance (four D4 blocks), as in `UOR-Foundation/lexlean` `examples/uor-atlas` and `afflom/atlas-explorer`.

**Proved.** The three descriptions are in one-to-one correspondence. All 256 graph edges go to inner product -1. The scope rotation (order 4) and the context rotation (order 8) preserve every inner product among the 96 roots, so they act as E8 symmetries of the instance. Negation in E8 is the context rotation applied four times.

**Not established.** That any trained language model is a projection of the Atlas (experiments in progress, no result). A topology on the Atlas. Uniqueness of the correspondence (4,608 pairs of symmetries admit one). A theorem connecting the 12,288-cell belt to the E8 instance.

**Verify:** `cd prism-init/atlas-claim && npx prism-code@0.11.8 check --json` in that repository. Expected: 53 declared, 53 proved.

**Content addresses (BLAKE3):** the 96-cell object `b5f1bc9228d25eb73fa62cfc62ff656a31d95f10ac3b542afdb440b863535b47`; the holo with all proofs `729f035f84ad17cc56cb8563ea122b68048afbe323942c8f7ef490f3c7342363`.

## How this repository fits

This repository holds the only prior measurements of E8 and the Atlas on language models that I found (for example `archive/evidence/b3-e8-smollm2-360m-2026-09-29.json` and `archive/labs/e8-orbit-memory-2026-10-11/`). atlas-core's report cites them as mixed, leaning negative, and does not replace them.

## Points of agreement

- `archive/addr_prism_correspondence.md` says content labels "carry no order, no distance". atlas-core proves the same on a toy: an injective address applied to a model alone destroys a projection, and applied to space and model alike it keeps it. Position comes from the structural coordinate; the content address certifies it.
- The archive notes the `atlas-12288` byte classifier is lossy. atlas-core proves it: bytes 0 and 96 share a class.

## Request

The 2026-08-18 audit lists `tf1-pkg/` as an untracked directory, and a later note says it was left out of the consolidation. TF1 is cited by `uor-matmul` and is not published. Could it be published? The four-block decomposition quoted in the issues here (global 1, modality T - 1, context O - 1, interaction (T - 1)(O - 1)) is exactly the kind of named structure the deciding experiment needs.
