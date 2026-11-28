import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
a = "## Does an integer-only representation enable the result?"
b = """## Wider survey: four more sources (read, not run)

Sources: `UOR-Foundation/atlas-embeddings`, `UOR-Foundation/f1`, `UOR-Foundation/uor-r4`, the public repos of `afflom`, and `The-UOR-Foundation-Archive`. Read through clones and the GitHub API. Nothing was built or run, so "proved" below means "stated as a Lean theorem in that repo", not checked here.

There are at least five objects called "the Atlas":

| Where | What it is | What is proved about it |
| --- | --- | --- |
| `lexlean/examples/uor-atlas`, `atlas-explorer` | 48 of E8's 120 root classes, in four D4 blocks | A large Lean proof graph. Re-check by Lean in progress here. |
| `f1` (`AtlasClasses.lean`, quoting an unpublished `uor-atlas.md`) | A byte split into scope q = 4, modality T = 3, context O = 8, giving 96 classes; a belt of 48 pages of 256 bytes, extent 12288 | Number identities by `decide`, such as `belt_extent`. The module calls itself a finite fixture. |
| `atlas-12288` (archived) | 48 pages, 256 bytes, 96 classes by `b % 96` | Nothing. `uor-r4` notes this classifier is lossy: bytes 0 and 96 collide. |
| `atlas-embeddings` | A 96-vertex graph with six-coordinate labels, mapped to 96 E8 roots | Counts by `decide`. The map to E8 is a hard-coded table; injectivity and norms are tested, edge preservation is not. The "12,288-cell action functional" origin is a placeholder that returns the constant 96. Its Lean and Rust neighbour rules differ. |
| `uor-matmul` | The parameter instance (q, T, O) = (4, 3, 8) with 96 classes | Cited from upstream, not in the repo. |

So the bridge between 12288 and the 96 classes does exist as a definition: 12288 is an address space of 48 x 256 cells, and also 96 x 128. What is still missing is a proved map from that address space to the 48-class E8 instance. The number 96 means three different things across these sources: byte classes, graph vertices, and roots in an instance.

The theory's two primary documents are unpublished:

- `uor-atlas.md`, the Atlas specification that `f1` quotes by section.
- TF1, "Formalization of the Transformer over the UOR Atlas", cited by `uor-matmul`. The only trace is `tf1-pkg/`, an untracked directory named in a `uor-r4` audit, which a later consolidation note says was left out.
- From `uor-r4` issue text, TF1 defines a spectral operator that splits a 24-dimensional carrier (T x O) into four blocks: global 1, modality T - 1 = 2, context O - 1 = 7, interaction (T - 1)(O - 1) = 14. That sums to 24. The same issue says the per-block form discards "15 of 24 dimensions", which does not match 14; the document is needed to resolve this.

Prior measurements on language models already exist, in `uor-r4`, and they lean negative:

- `archive/evidence/b3-e8-smollm2-360m-2026-09-29.json`: quantizing SmolLM2-360M weights to an E8-based 2-bit lattice code raised loss by 11.6 nats, against 0.07 for plain 4-bit rounding and 0.73 for 3-bit.
- `archive/labs/e8-orbit-memory-2026-10-11/README.md`: replacing half the MLP layers with an E8 memory stayed within the quality bar (+0.033), and the decision was "keep and iterate"; but its headline is that learned keys beat fixed E8 addresses.
- An issue testing the TF1 interaction block on a corpus closed as negative: "0 of 15 pairs qualify".
- `archive/addr_prism_correspondence.md` states that content labels "carry no order, no distance". That agrees with the T3 theorems here.

On "topological space":

- The archived `atlas` repo describes a "12,288-cell toroidal boundary". A torus on 48 x 256 cells is a precise candidate: the grid with wrap-around in both directions.
- The UTQC paper (`afflom/UOR-Atlas-UTQC`) reads a modal logic as a topology on a 24-class carrier.
- `f1`'s "Atlas topology" module proves facts about spheres and Bott periods, with no space defined.
- No source proves that the Atlas carries either topology, and none connects a topology to model representations.

On content addresses as coordinates: `uor-addr` uses BLAKE3 labels and describes a model registry; `mnist` addresses integer weight tensors by SHA-256. No source uses a content label as a coordinate for activations or tokens.

Neither `atlas-embeddings` nor `f1` mentions language models. `f1` uses no Mathlib and constructs no root system, Weyl group or group action, so it offers little to reuse here beyond its audit discipline.

## Does an integer-only representation enable the result?"""
assert a in s
s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
