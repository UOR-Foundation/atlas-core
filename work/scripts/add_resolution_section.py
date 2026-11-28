import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
a = "## A canonical definition of the Atlas: draft, with what is proved"
b = """## The conflict resolved (proved)

Which of the three things gives: two of them. The identification changes, and the mirror convention is dropped. In return the two rotations become genuine E8 symmetries.

How it was found. I computed every isometry that maps the instance's 96 roots to themselves: 9,216 of them, which is 2 x 4,608 and agrees with the gauge-group order in the LexLean Atlas source. Then an exhaustive search, by stages ([equivariant2.py](work/scripts/equivariant2.py)):

| Stage | Survivors |
| --- | --- |
| Commuting pairs, one of order 4 and one of order 8 | 29,568 |
| Pairs that move every root, so they can play the scope and context rotations | 4,608 |
| With four group elements that send every root to inner product -1 and form a 4-cube | 4,608 |
| With the three levels joined at inner product -1 | 4,608 |
| With the modality reflection (d to 2 - d) also preserving inner products | 0 |

In all 4,608 cases the four edge directions are the scope rotation and the scope rotation composed with two context steps, up to a shift. The context double-step alone, which the second bridge used, is never an edge direction. That is why the second bridge could not be made to respect E8.

What is now proved. Source: [Equivariant.lex.tex](prism-init/atlas-claim/app/src/Equivariant.lex.tex), generated and simulated first by [gen_equivariant.py](work/scripts/gen_equivariant.py). App total: 53 of 53 theorems; `build`, `verify` and `check` exit 0; 47 theorems use no axioms and 6 declare `Quot.sound, propext`.

| Theorem | What it says |
| --- | --- |
| `classes_and_vertices_are_in_bijection` | The new identification of the 96 byte classes with the 96 label vertices is one to one and onto. |
| `the_three_transforms_are_symmetries_of_the_graph` | All three transforms send edges to edges and non-edges to non-edges. |
| `the_map_is_a_bijection_onto_the_48_class_instance` | The classes go one to one onto the 96 roots of the instance. |
| `every_edge_goes_to_inner_product_minus_one` | All 256 edges. |
| `sigma_preserves_every_inner_product`, `tau_preserves_every_inner_product` | Each rotation keeps all 9,216 inner products among the images. Since the images span the 8-dimensional space, each rotation is a linear symmetry of E8 that maps the instance to itself. (The step from "keeps inner products" to "linear" is standard linear algebra and is not itself in the model.) |
| `negation_is_the_half_turn_of_the_context` | Negation in E8 is the context rotation applied four times. |
| `the_modality_reflection_does_not_preserve_inner_products` | Read as d to 2 - d, the reflection is a symmetry of the graph and not of E8. |

Gate test: claiming the reflection does preserve inner products made `check` exit 1.

What gave way, precisely:

- The mirror. In the first bridge the graph's mirror (the last label bit) was negation. Here negation is the half-turn of the context. The graph's mirror keeps no special role in E8.
- The identification. Edges inside a level join a class to its scope neighbours and to its scope-plus-two-context-steps neighbours.
- The modality reflection cannot be saved in this reading, and the reason is simple: it fixes the 32 middle classes, and a linear map that fixes that many roots of the instance is forced. The specification's reflection must be a different map. The F1 file states it only on a two-valued quantity, which suggests it is not d to 2 - d.

Scope of the search. It covers every identification in which each of the three levels is one orbit of the two rotations. It does not cover identifications that mix the two outer levels.

Not unique. 4,608 pairs survive. Whether they are one solution up to the instance's symmetries is not determined. The model fixes one.

## Content addressing: what it anchors, and the limit of "universal lossless encoder"

The unified object now has one address. [atlas-core.json](atlas-core.json) lists the 96 cells. Each cell carries its structural coordinate (class, scope, modality, context, label, E8 root) and the BLAKE3 address of that coordinate record; the whole object has the address `blake3:b5f1bc92...535b47`. [atlas-seal.json](work/atlas-seal.json) holds the addresses of every model file and of the built holo, `blake3:729f035f...7342363`, which carries the proofs. Anyone can recompute the addresses and replay the proofs. In that sense the object is self-verifying.

One blocker on doing more of this inside LexLean: binding a data file to a model by its address (LexLean's `artifact` form) needs project schema 2, which `prism-code` 0.11.8 refuses (`LLC0103`). So the tables are inside the model source, and the addresses are computed outside the model.

Proved limits ([Limits.lex.tex](prism-init/atlas-claim/app/src/Limits.lex.tex)):

- `the_belt_address_is_lossless`, `the_belt_has_exactly_12288_addresses`: page and byte map one to one onto 12,288 addresses, checked over every cell.
- `the_class_of_a_byte_loses_information`: bytes 0 and 96 have the same class. 256 bytes cannot map one to one into 96 classes.
- `one_belt_cell_holds_fewer_than_14_bits`: 12,288 is less than 2^14.

What follows for "a universal lossless bijective encoder in which everything, including every LLM, is a projection of the Atlas":

- A finite object cannot hold everything losslessly. A model has billions of numbers; a cell holds under 14 bits. No bijection from models to cells exists, by counting.
- What does exist is ordinary and exact: any data is a sequence of bytes, and each byte, with a page number, is a belt address. That is lossless and bijective, and it is positional notation. It says nothing about what the data means.
- A projection that keeps structure is necessarily lossy. Projecting a model's 1,536-dimensional state onto anything built from a 96-element object discards most of it. The scientific question is whether what survives is the part that matters. That is the experiment, and it is still open.
- A hash addresses and verifies. It does not place. Position comes from the structural coordinate.

So the consistent form of the vision: the Atlas is a finite, exactly specified, self-verifying coordinate object; data is addressed into it losslessly as byte sequences; and a model is projected onto it lossily, with the claim that the projection keeps what matters. The first two parts are now proved or trivially true. The third is the only part that is a discovery if true, and nothing yet supports it.

## A canonical definition of the Atlas: draft, with what is proved"""
assert a in s
s = s.replace(a, b, 1)
s = s.replace("with 39 theorems kernel-proved, including two bridges that join three of the Atlas objects.", "with 53 theorems kernel-proved, including bridges that join three of the Atlas objects into one structure on which the two rotations act as E8 symmetries.")
a = "4. The bridge from 2 to 3. Proved here, with the limits above."
b = "4. The bridge from 1 and 2 to 3. Proved here in its resolved form: byte classes, label vertices and instance roots are one set of 96 cells, the two rotations are E8 symmetries, and negation is the context half-turn."
assert a in s
s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
