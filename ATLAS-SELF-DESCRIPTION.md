# The Atlas, in its own terms

Study of 2026-11-28, local. Brief: [ATLAS-SELF-STUDY.txt](ATLAS-SELF-STUDY.txt).

Every statement is marked one of three ways.

- **Proved**: Lean's kernel accepted it in this run, through `prism-code` 0.11.8. The app stands at 88 of 88 theorems; `check`, `build` and `verify` exit 0. The theorems of this study are in [Census.lex.tex](prism-init/atlas-claim/app/src/Census.lex.tex).
- **Computed**: a script produced it ([census.py](work/scripts/census.py), [census2.py](work/scripts/census2.py)). Treat it as a conjecture.
- **Read**: taken from a source.

Each structure is also tagged FORCED (every symmetry keeps it), CHOSEN (one of several equivalent options) or IMPOSED (brought by us).

## 1. What the Atlas is

The Atlas is 96 vectors of equal length in 8-dimensional space that come in 48 opposite pairs. Every vector sees the others the same way: itself, its opposite, 20 at 60 degrees, 20 at 120 degrees and 54 at right angles. Together they form a tight frame, so they treat every direction of the space equally. Their integer combinations fill the whole lattice they live in, and reflecting them in one another produces 240 vectors, so the 96 are a generating part of a larger closed system and are not closed themselves. The object has 9,216 symmetries, which can move any vector to any other. Those symmetries keep six nested ways of cutting the 96 into equal blocks, and nothing else of that kind. Everything else attached to the Atlas in the sources is a choice made on top of this: the graph, the three levels, the eight contexts and the two rotations.

## 2. Assumption ledger

| Name from outside | Used as a premise? | Status after the study |
| --- | --- | --- |
| E8, root system | No | Recognised afterwards: the vectors are roots of the E8 instance (proved earlier, `the_map_is_a_bijection_onto_the_48_class_instance`). The closure under reflections has 240 vectors (computed). |
| D4 blocks | No | Recognised: the forced blocks of 24 have the inner-product counts of D4 (8, 8, 6), computed. |
| Byte classes (scope, modality, context) | Only as cell numbers | Scope is forced. Modality and context are chosen. |
| The 256-edge graph | No | Chosen: one of 144 equivalent copies. |
| 12288, 128, 256 | No | Not produced by the object. |
| Topology | No | Not produced by the object. |
| Language models | No | Not used anywhere in this study. |

## 3. Invariants

| Invariant | Value | Tag | Status |
| --- | --- | --- | --- |
| Inner products seen from any cell | 1 itself, 1 opposite, 20 at +1, 20 at -1, 54 at 0 | FORCED | Proved: `every_cell_sees_1_20_54_20_1` |
| Tight frame | The sum of v v^T is a multiple of the identity | FORCED | Proved: `the_vectors_form_a_tight_frame` |
| Averages reproduced exactly | Degree 2 yes (so degree 3, by the opposite pairs); degree 4 no | FORCED | Proved as arithmetic on the census: `the_second_moment_identity_holds_and_the_fourth_fails` |
| Kinds of pairs the symmetries distinguish | 11. The +1 pairs split 8 and 12; the -1 pairs split 8 and 12; the right-angle pairs split 2, 6, 6, 16, 24 | FORCED | Computed |
| Do the five inner-product values alone form an association scheme | No. The object distinguishes more than the inner product does | FORCED | Computed |
| Rank | 8 | FORCED | Computed |
| Lattice generated | The whole ambient lattice, index 1 | FORCED | Computed |
| Closure under its own reflections | 240 vectors | FORCED | Computed |
| Spectrum of the -1 relation | 20 once, 8 twice, 4 nine times, 2 forty times, 0 eighteen times, -4 eighteen times, -10 eight times | FORCED | Computed |

## 4. Symmetry

| Fact | Value | Status |
| --- | --- | --- |
| Number of symmetries | 9,216 = 2^10 x 3^2 | Computed twice, by two searches. Not proved: see blockers. |
| Generators | The two rotations and two involutions generate all of them (subgroup sizes 32, 4,608, 9,216) | The two involutions are proved to be symmetries: `flip_0_is_a_symmetry_of_the_vectors`, `flip_1_is_a_symmetry_of_the_vectors`. The rotations were proved earlier. That these four generate exactly 9,216 is computed. |
| Any cell can be moved to any other | Yes | Proved: `every_cell_is_reached_from_cell_zero` |
| Symmetries fixing one cell | 96 | Computed |
| Centre | The identity and negation only | Computed |
| Solvable | Yes. Derived series 9,216, 1,152, 288, 32, 2, 1 | Computed |
| Conjugacy classes | 65 | Computed |
| Element orders | 1, 2, 3, 4, 6, 8, 12, 24, with counts 1, 575, 80, 1,856, 1,648, 2,688, 1,600, 768 | Computed |
| Fewest generators | More than two, in a random test of 60 pairs | Computed |

### The object's own decompositions

Six systems of blocks are kept by every symmetry. All six are proved kept by the four generators.

| Blocks | Size | What a block is | Theorem |
| --- | --- | --- | --- |
| 48 | 2 | A vector and its opposite | `the_48_blocks_of_2_are_preserved` |
| 24 | 4 | Two perpendicular lines | `the_24_blocks_of_4_are_preserved` |
| 12 | 8 | Four mutually perpendicular lines | `the_12_blocks_of_8_are_preserved` |
| 6 | 16 | Eight mutually perpendicular lines: a full orthogonal frame of the space | `the_6_blocks_of_16_are_preserved` |
| 4 | 24 | From one cell: 8 at +1, 8 at -1, 6 at right angles | `the_4_blocks_of_24_are_preserved` |
| 2 | 48 | Two halves | `the_2_blocks_of_48_are_preserved` |

How they nest (computed): 2 inside 4 inside 16 inside 48, and 2 inside 8 inside both 16 and 24, and 24 inside 48. The blocks of 4 are not inside the blocks of 8 or 24.

That these six are all the block systems is computed, not proved.

Familiar splits, tested against the symmetries:

- The four scopes are exactly the four blocks of 24. FORCED. Proved: `the_blocks_of_24_are_the_four_scopes`.
- The three levels (modality) are not kept. CHOSEN. Proved by witness: `the_three_levels_are_not_preserved`.
- The eight contexts are not kept. CHOSEN. Computed.
- The 256-edge graph is not kept. CHOSEN. Proved by witness: `the_256_edge_graph_is_not_preserved`. Only 64 symmetries keep it, so it is one of 144 equivalent copies (computed). Its mirror is not a symmetry of the vectors (computed).

No forced split into 3, into 8 or into 32 exists.

### Is the correspondence unique? Yes, in the sense that matters

The 4,608 pairs that can play the two rotations fall into 16 classes under the symmetries (computed). But they generate only 36 distinct rotation groups, and all 36 are equivalent under the symmetries (computed). So the rotation group is unique up to symmetry, and the 16 classes are 16 ways of naming its generators. This closes the open question from the main report.

## 5. Canonical form

Definition. From the table of inner products alone: build a spanning sequence of cells by always taking the least new row of inner products that raises the rank, keeping every tie; order all cells by their inner products with that sequence; take the least resulting table. The result does not depend on the order of the cells or on any rotation of the vectors, so its address belongs to the object and not to one way of writing it down.

Result (computed, [census3.py](work/scripts/census3.py)):

- Canonical address of the Atlas: `blake3:d97353491d1c9b7e6a353d192e80e36932365fd6501614ed8f012f078f5897b5`.
- It came out the same from three other presentations of the object: the cells shuffled, the coordinates permuted and sign-flipped, and the whole set negated and reversed.
- 73,728 spanning sequences tie at the end. That is 8 x 9,216, a multiple of the symmetry count, as it must be if every symmetry carries one tied sequence to another. This is an independent consistency check on the count 9,216.

Recomputed with integers and exact fractions only ([canonical_int.py](work/scripts/canonical_int.py)): the same address, the same 73,728 ties, unchanged under two further presentations.

Not proved: that the procedure returns the same table for every possible presentation. That is a statement about the procedure, tested here on four presentations. The earlier address, `blake3:b5f1bc92...535b47`, is of one presentation (the cell list in class order).

## 6. Audit of the parameters and transforms in the sources

| Item | Produced by the object? | How |
| --- | --- | --- |
| 96 | Yes | The number of cells |
| 48 | Yes | Opposite pairs; also the two halves |
| 24 | Yes | Size of a scope block; number of blocks of 4 |
| 12 | Yes | Number of blocks of 8; also 12 of the 20 neighbours at +1 lie outside the cell's scope |
| 8 | Yes | The dimension; a block size; 8 of the 20 neighbours at +1 lie inside the cell's scope |
| 4 | Yes | The four scopes |
| 3 | Only as a factor | 96 = 3 x 32 and 9,216 = 2^10 x 3^2. No forced three-way split exists |
| 128, 256, 12288 | No | None of the counts computed here equals them. 256 appears only as the lattice determinant in doubled coordinates, which is an effect of the doubling |
| Negation | Yes, singled out | The only symmetry besides the identity that commutes with all others |
| The two rotations | Offered, not singled out | One rotation group among 36 equivalent ones |
| The graph and its mirror | Offered, not singled out | One graph among 144; the mirror is not a symmetry |
| The modality reflection | Offered in a twisted form | 36 involutions swap the two outer levels. All of them normalise the rotation group. None commutes with the context rotation; 4 commute with the scope rotation. So a reflection exists as a symmetry, and it must twist the context rotation |

## 7. What the object can be used for, derived from what it is

| Use | What makes it possible | A test that could show it fails |
| --- | --- | --- |
| Exact analysis and synthesis of any 8-dimensional vector: take its 96 inner products with the cells, and recover it by summing them back and dividing by a constant | The tight frame (proved) | The frame identity failing for one coordinate pair |
| Error detection in those 96 numbers: valid readings fill only an 8-dimensional part of a 96-dimensional space | The tight frame, rank 8 | A corrupted reading that still reconstructs consistently |
| Quantizing a direction to the nearest cell, in exact integer arithmetic | Integer coordinates; nearest neighbours at 60 degrees | Two cells closer than 60 degrees |
| A multi-resolution address for a cell: half, then scope, then finer blocks | The six forced block systems and their nesting | A symmetry that breaks a block |
| Six exact coordinate systems for the space | The six blocks of 16, each an orthogonal frame | A block of 16 containing two cells that are not perpendicular or opposite |
| Reaching every point of the ambient lattice by integer combinations of cells | Lattice index 1 (computed) | A lattice point not reachable |
| Exact averages of polynomials up to degree 3 | The second-moment identity (proved) | Fails at degree 4, proved |
| Giving the cells a multiplication | Sampling found at least 15 different group structures on the 96 cells, none commutative | These are choices. The object prefers none of them |

Capacity: one cell is one of 96, about 6.58 bits. A sequence of cells encodes any data losslessly as digits in base 96, which is positional notation.

## 8. Shortest complete presentation

One vector and four maps. Start from the vector (-1, 0, -1, 0, 0, 0, 0, 0). Apply the two rotations and the two involutions repeatedly. Exactly 96 vectors appear, and they are the Atlas (computed: [census4.json](work/census4.json) holds the four matrices; two have integer entries and two have half-integer entries; all four are orthogonal). At the level of cells this is proved: `every_cell_is_reached_from_cell_zero`.

## 9. What the object does not determine, and open questions

- It does not determine a three-way split, an eight-way split, a graph, a topology, or the numbers 128, 256 and 12288. Each of these has to be added, and the sources add them.
- It does not determine a multiplication on its cells.
- It says nothing about language models.

Blockers, named:

- The exact symmetry count, and the completeness of the six block systems, need a search over all symmetries. That is beyond `decide` at this size, so both stay computed.
- The lattice index and the 240-vector closure need signed arithmetic and determinants, which the app's Nat-only encoding makes impractical. They stay computed.
- `depth`, `parent`, `via` and `apply` cannot be used as definition names in this LexLean; the checker reads one of them as a value. The names were changed.

Open questions:

- What is the object made of the 11 kinds of pairs? It is finer than the inner products and may have a known name.
- Which of the 36 twisted reflections, if any, is the one the specification means?
- Whether the 54 right-angle neighbours, split 2, 6, 6, 16, 24, are explained entirely by the block systems.
