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

The data embedded in `index.html` (`const D`: the 120 class representatives and the instance's four blocks) is the source of the E8 instance used in atlas-core. The properties it displays are re-proved there natively: 120 classes with 56 neighbours each, 48 classes in four D4 blocks of 12, 20 neighbours inside and 24 outside.

## Findings that may interest you

- The instance's 96 roots have exactly 9,216 symmetries, computed independently, which is 2 x 4,608 and agrees with `gaugeOrderW0`.
- In that group, 4,608 commuting pairs (one of order 4, one of order 8) act freely and can play the scope and context rotations of the byte-class Atlas. Every one gives a correspondence in which the label graph's edges go to inner product -1.
- `atlas-embeddings` is archived, so noting this here: under the vertex and root orderings in its source, its hard-coded `CERTIFIED_EMBEDDING` table sends 52 of 256 edges to inner product -1, and the mirror to the negative root for 32 of 96 vertices. This is from a reconstruction of the orderings, not from running its code, so it deserves a second look by someone who knows the intended orderings.

## Requests

- `uor-atlas.md` and TF1 ("Formalization of the Transformer over the UOR Atlas") are cited by `f1` and `uor-matmul` and are not published. They would settle what the modality reflection is and how the Atlas group is meant to act on a model's representation space.
