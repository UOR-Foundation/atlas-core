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

`examples/uor-atlas` is the E8 object the cells map onto. The instance's 48 classes, four D4 blocks and the 20 inside / 24 outside count are re-proved natively in LexLean 1.2 in atlas-core, and the symmetry count of the instance's 96 roots was computed independently as 9,216 = 2 x 4,608, agreeing with the gauge order here.

## Two things that would help

- `prism-code` 0.11.8 refuses `examples/uor-atlas` (`LLC0103`, unsupported project schema `lexlean/project/2`), and for the same reason cannot use the `artifact` form to bind a data file to a model by its BLAKE3 label. With schema 2 support, the 96-cell table could be a content-addressed artifact inside the model.
- The example was re-checked outside `lexlean verify` by compiling its generated modules one at a time with `lean` under v4.32.2. A plain parallel build exhausted memory on a 28 GB machine. 60 of 86 modules had passed with no failures at the time of writing.
