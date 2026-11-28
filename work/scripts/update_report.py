import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()


def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b)


rep("Status: Phases 1 to 3 done. Phase 4 (experiments on real LLMs) not run. No verdict on real LLMs yet.",
    "Status: Phases 1 to 3 done, with 20 theorems kernel-proved. Phase 4 (experiments on real LLMs) was started and died without results. No verdict on real LLMs yet.")
rep("What is proved here is narrower: a definition of Projection that can fail, that refuses a content address, and that separates an Atlas space from a null space, on a 4-dimensional integer toy.",
    "What is proved here is narrower. First, the E8 Atlas instance itself: 48 classes in four D4 blocks, built and checked natively. Second, a definition of Projection that can fail, that refuses a content address, and that separates an Atlas space from a null space, on a 4-dimensional integer toy.")
rep("Result: 13 of 13 theorems proved by Lean's kernel, every one with axioms `[]`. `verify` exit 0, identities verified, level P0.",
    "Result: 20 of 20 theorems proved by Lean's kernel, every one with axioms `[]`. `build`, `verify` and `check` exit 0, identities verified, level P0.")
rep("| T2 | `t2_atlas_space_projects_onto_model_a`",
    "| T1, full Atlas | In [E8.lex.tex](prism-init/atlas-claim/app/src/E8.lex.tex): `e8_all_120_representatives_are_roots`, `e8_the_120_classes_are_distinct`, `e8_every_class_has_56_neighbours`, `atlas_instance_has_48_distinct_classes`, `atlas_blocks_are_four_d4_blocks_of_12`, `atlas_instance_is_tight_20_inside_24_outside` | Proved | The 120 representatives and the instance A0 are the data embedded in the explorer page. That these 120 classes are all of E8's roots, and the group order, stay imported (`Roots.T5`, `Group.T59`). The 20 inside, 24 outside count agrees with the statement of `Blocks.T10b`. |\n| T2 | `t2_atlas_space_projects_onto_model_a`")
rep("| T3 | `t3_address_is_injective`, `t3_addressed_model_has_the_same_states`, `t3_addressed_model_is_not_a_projection` | Proved |",
    "| T3 | `t3_address_is_injective`, `t3_addressed_model_has_the_same_states`, `t3_addressed_model_is_not_a_projection`, `t3_addressing_space_and_model_alike_keeps_the_projection` | Proved |")
rep("Verdict on the formal layer: the definition is proved non-trivial on a toy. Nothing here is a theorem about a trained LLM.",
    """Verdict on the formal layer: the definition is proved non-trivial on a toy. Nothing here is a theorem about a trained LLM.

What the four T3 theorems say about content addressing, precisely. An address is injective, so it names every point uniquely. Addressing the model alone destroys the projection, although every hidden state is kept. Addressing the space and the model alike keeps it. So on this toy an address is a consistent index for which point is meant, and it carries no geometry of its own. The thesis "content addresses are a universal coordinate system" is supported in the sense of naming, and refuted in the sense of position.

## The GPT-3 match: 12288 and 96

GPT-3 davinci has width 12288, 96 layers and 96 attention heads of size 128, so 12288 = 96 x 128. The Atlas chain has D8 = D6 x D7 = 96 x 128 = 12288 (`Parameters.T4`, and `t1_parameter_chain` here). The two factorizations are the same. This is not evidence yet, for four reasons:

- The GPT-3 numbers are settings its engineers chose before training. They are not something training discovered.
- Both sides draw from the same small pool, 3 x 2^k. Transformer widths (768, 1536, 3072, 12288) and depths (12, 24, 48, 96) are almost all of that form, and so are 48, 96 and 12288. Matches are expected by chance.
- 96 names different kinds of things: a count of layers or heads on one side, a count of roots in an instance on the other.
- Plato's Key transfers between widths from 1,536 to 5,120. A mechanism tied to width 12288 cannot explain that.

It would become evidence if the theory predicted, in advance, a structure inside a model that can be measured, for example that the residual space splits into 96 Atlas-indexed parts of 128 dimensions in a basis the theory names. GPT-3's weights are not public, so this cannot be tested on GPT-3 itself.""")
rep("## E1 to E4: running, no results yet", "## E1 to E4: started, no results")
rep("This machine has an integrated Radeon GPU without CUDA,",
    "The first run died after loading the first model, most likely at the 10-minute limit of the background task, and wrote no result. C: then had 0.24 GB free, so it was not restarted. It needs about 15 GB free to run again: 8 GB of models plus headroom for the pagefile.\n\nThis machine has an integrated Radeon GPU without CUDA,")
rep("9,3xx facts", "9,646 facts")
rep("- `lexlean verify` on `uor-atlas` did not run. The LexLean MCP gateway refused the project (`project-refused`; it is language 1.0, the gateway serves 1.2).",
    "- `lexlean verify` on `uor-atlas` did not run. The LexLean MCP gateway refused the project (`project-refused`; it is language 1.0, the gateway serves 1.2). `prism-code check` refused it too (`LLC0103`, unsupported project schema `lexlean/project/2`).")
rep("- Buzz: no Nostr key is set on this machine and desktop pairing is not available on Windows. Nothing was joined or posted.\n- Phase 4 needs a GPU machine or a decision to run a small-model pilot.",
    "- Phase 4 needs about 15 GB free on C:, or a machine with a CUDA GPU.\n- \"Topological space\": nothing in any source gives the Atlas a topology. As built and proved, it is a finite set of root classes with an adjacency relation and a symmetry group. The thesis needs to say which topology it means before that word can be tested.")
rep("There is a kernel-checked definition of \"projection\" under which an Atlas-shaped space passes, a same-size null space fails and a content address fails, on a 4-dimensional integer toy, and nothing yet connects it to any trained LLM.",
    "The 48-class E8 Atlas instance exists as a kernel-checked object, and there is a kernel-checked definition of \"projection\" under which an Atlas-shaped space passes, a same-size null space fails and a content address fails on a 4-dimensional integer toy; nothing yet connects either to any trained LLM.")
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("report updated")
