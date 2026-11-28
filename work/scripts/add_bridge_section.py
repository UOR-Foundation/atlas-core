import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
a = "## Does an integer-only representation enable the result?"
b = """## The bridge: the 96-vertex Atlas maps onto the E8 instance (proved)

Question: can the 96-vertex Atlas of `atlas-embeddings` be mapped into E8 deterministically, and how does it relate to the 48-class E8 instance?

Answer: yes. One explicit map joins the two objects, and Lean's kernel checked it. Source: [Bridge.lex.tex](prism-init/atlas-claim/app/src/Bridge.lex.tex), generated and simulated first by [gen_bridge.py](work/scripts/gen_bridge.py). App total: 33 of 33 theorems, `build`, `verify` and `check` exit 0, axioms `[]` for every bridge theorem.

| Theorem | What it says |
| --- | --- |
| `atlas_graph_has_256_edges_and_degrees_five_or_six` | The graph, computed in LexLean from the vertex number by the repo's own rule, has 256 edges and degrees 5 or 6. |
| `bridge_images_are_e8_roots`, `bridge_is_injective` | The 96 vertices go to 96 distinct E8 roots. |
| `bridge_sends_every_edge_to_inner_product_minus_one` | Every edge goes to a pair of roots with inner product -1. This is the property the repo's definition requires and never tested. |
| `bridge_sends_the_mirror_to_the_negative_root` | The mirror (flipping the last label bit) goes to negation. |
| `bridge_image_is_exactly_the_48_class_instance` | The image is exactly the 96 roots of the explorer's 48-class instance. This is the bridge between the two Atlases. |
| `bridge_is_not_induced_every_image_root_has_20_partners` | Each image root has 20 image roots at inner product -1, while a vertex has 5 or 6 neighbours. So the Atlas graph is a proper part of the instance's geometry: 256 of its 960 such pairs. |

Gate test: swapping two entries of the map made `check` exit 1, rejecting the edge and mirror theorems. The map was then restored.

Three limits, stated plainly:

- The map is one of many. The search found it in under a second, and found other maps just as fast. "Injective and edges go to inner product -1" is a weak condition, so nothing here shows the map is canonical or unique up to symmetry, as `atlas-embeddings` claims.
- The repo's own "certified" table does not satisfy its own definition. Under the vertex and root orderings in its source, it sends 52 of 256 edges to inner product -1, and the mirror to the negative root for 32 of 96 vertices. This is from my reconstruction of its orderings in [bridge_solve.py](work/scripts/bridge_solve.py), not from running its code.
- An induced embedding (edges exactly where the inner product is -1) onto the instance is impossible, by the count above. Whether one exists onto some other 96 roots is open: a search of 200,000 steps found none and proves nothing.

## A canonical definition of the Atlas: draft, with what is proved

What can be written down today as one object, each part marked by its status.

1. Parameters. (q, T, O) = (4, 3, 8), giving 96 = q x T x O, 24 = T x O, 128 = 2^(O-1), 12288 = 96 x 128 = 48 x 256. Proved here as arithmetic (`t1_parameter_chain`).
2. The label graph. 96 vertices, labelled by five bits and one three-valued coordinate; 256 edges; a mirror that pairs the vertices into 48 pairs. Proved here.
3. The E8 realization. 120 root classes, each with 56 neighbours; the instance of 48 classes in four D4 blocks, tight 20 inside and 24 outside. Proved here. The count of instances (75,600) and the symmetry group order (348,364,800) are in the LexLean Atlas source; the re-check by Lean is running.
4. The bridge from 2 to 3. Proved here, with the limits above.
5. The address belt. 48 pages of 256 bytes, 12288 cells; a byte goes to one of 96 classes. Defined in `f1` from the unpublished `uor-atlas.md`. Not yet connected by any theorem to parts 2 to 4.
6. A topology. Not defined in any source. Two candidates are named: a torus on the 48 x 256 belt, and the graph itself with its path distance.
7. Projection of a model. Defined here on a toy and proved able to fail. Not established for any trained model.

Open bridges, in the order I would attack them:

- Byte classes to label vertices. The 96 classes are indexed by (scope below 4, modality below 3, context below 8), and the 96 labels by (five bits, one three-valued coordinate). The sizes match as 32 x 3 both ways. The test: find an identification under which the spec's three transforms (orders 4, 8 and 2) act as symmetries of the label graph. This is a finite search and its result can be proved in LexLean.
- Belt to instance. State what a cell of the 12288 belt is in E8 terms. 96 x 128 suggests (root of the instance, half-integer root), since E8 has 128 half-integer roots. That is a guess to test, not a result.
- Uniqueness. Find the extra conditions that make the bridge unique up to E8 symmetry, or show none do.

On content addresses as coordinates. Two different things are being called a coordinate:

- A structural coordinate: the label, the class index, the belt address. It has neighbours and distance, so one can navigate by it.
- A content address: a hash of the bytes. It is unique and self-verifying, and it has no neighbours and no distance. The T3 theorems here, and `uor-r4`'s own note ("no order, no distance"), say the same.

The version of the thesis that is consistent with everything proved: an object's place in the Atlas is a structural coordinate, and its content address is the certificate that the object at that place is the one claimed. Navigation uses the first; trust uses the second. A hash cannot do both jobs.

## Does an integer-only representation enable the result?"""
assert a in s
s = s.replace(a, b, 1)
s = s.replace("Status: Phases 1 to 3 done, with 20 theorems kernel-proved.", "Status: Phases 1 to 3 done, with 33 theorems kernel-proved, including a bridge between two of the Atlas objects.")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
