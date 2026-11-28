import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
a = "## A canonical definition of the Atlas: draft, with what is proved"
b = """## Second bridge: byte classes to label vertices (proved, with an obstruction)

Question: are the 96 byte classes of the Atlas specification the same object as the 96 label vertices?

Answer: they can be identified so that the specification's three transforms become symmetries of the label graph. Source: [Classes.lex.tex](prism-init/atlas-claim/app/src/Classes.lex.tex), generated and simulated first by [gen_classes.py](work/scripts/gen_classes.py). App total: 39 of 39 theorems, `build`, `verify` and `check` exit 0, axioms `[]`.

The identification. A class is (scope h below 4, modality d below 3, context l below 8), with index 24h + 8d + l as in `f1`. It goes to the vertex whose three-valued coordinate is d, whose side bit is l mod 2, and whose four cube bits are the Gray codes of h and of l div 2.

| Theorem | What it says |
| --- | --- |
| `classes_and_vertices_are_in_bijection` | The identification is one to one and onto. |
| `sigma_is_a_symmetry_of_the_atlas_graph` | Rotating the scope sends edges to edges and non-edges to non-edges. |
| `tau_is_a_symmetry_of_the_atlas_graph` | The same for rotating the context. |
| `mu_is_a_symmetry_of_the_atlas_graph` | The same for reflecting the modality. |
| `the_transforms_have_orders_four_eight_and_two` | The orders match the specification, and the two rotations move every class. |
| `tau_commutes_with_the_mirror_on_no_class` | The context rotation and the graph's mirror disagree on all 96 classes. |

Gate test: replacing the Gray code by the plain binary code made `check` exit 1, rejecting the scope and context theorems. The model was then restored.

What the last theorem costs. In the first bridge the mirror goes to negation in E8. Negation commutes with every linear map. So under this identification the context rotation cannot act on E8 as a linear symmetry while the mirror acts as negation: the two bridges cannot both be made to respect the E8 geometry at once. Either the identification, the mirror convention, or the expectation that the transforms are E8 symmetries has to give. The specification document would say which.

Two assumptions to check against the specification when it is available:

- The reflection of the modality is read as d to 2 - d. The `f1` file states only that it is an involution.
- The identification is one that works, found by construction. Nothing shows it is the one the specification intends, or that it is unique.

## A canonical definition of the Atlas: draft, with what is proved"""
assert a in s
s = s.replace(a, b, 1)
a = "- Byte classes to label vertices. The 96 classes are indexed by (scope below 4, modality below 3, context below 8), and the 96 labels by (five bits, one three-valued coordinate). The sizes match as 32 x 3 both ways. The test: find an identification under which the spec's three transforms (orders 4, 8 and 2) act as symmetries of the label graph. This is a finite search and its result can be proved in LexLean."
b = "- Byte classes to label vertices: done, see the second bridge above. What remains is an identification that also respects the E8 geometry, or a proof that none exists."
assert a in s
s = s.replace(a, b, 1)
s = s.replace("with 33 theorems kernel-proved, including a bridge between two of the Atlas objects.", "with 39 theorems kernel-proved, including two bridges that join three of the Atlas objects.")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
