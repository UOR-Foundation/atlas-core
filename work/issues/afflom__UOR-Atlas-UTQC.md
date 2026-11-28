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

The carrier of 24 classes here is T x O for the same parameters (T, O) = (3, 8) as the unified object, whose 96 cells are q x T x O with q = 4.

## A question this repository may be able to answer

The thesis under test describes the Atlas as a topological space. No source I found defines a topology on the 96 cells. Candidates seen so far: the modal-logic reading on the 24-class carrier in `docs/paper/sections/02_topological_base.tex`; a torus on the 48 x 256 belt (the archived `atlas` repository calls it a toroidal boundary); and the label graph with its path distance. Which is intended, and is it meant to extend from the 24-class carrier to the 96 cells?
