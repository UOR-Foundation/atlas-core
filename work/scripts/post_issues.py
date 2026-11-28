"""Open one cross-reference issue per repository. Bodies are written to work/issues/ first.
Usage: post_issues.py <workspace root> [--post]"""
import sys, os, subprocess, json

R = sys.argv[1]
post = "--post" in sys.argv
TITLE = "Cross-reference: one kernel-checked Atlas object now ties the Atlas sources together (atlas-core)"
COMMON = """Several UOR sources use the name "Atlas" for different objects. Three of them are now joined in one structure whose properties are proved by Lean's kernel (LexLean 1.2 through `prism-code` 0.11.8; 53 theorems; `check`, `build` and `verify` pass). It is published at https://github.com/UOR-Foundation/atlas-core so later work can cite one object. This issue records how this repository fits.

**The unified object: 96 cells.** Each cell is at once

- a byte class (scope below 4, modality below 3, context below 8; index 24h + 8d + l), as in `UOR-Foundation/f1`;
- a vertex of the 96-vertex label graph (five bits and one three-valued coordinate, 256 edges), as in `atlas-embeddings`;
- one of the 96 roots of the 48-class E8 instance (four D4 blocks), as in `UOR-Foundation/lexlean` `examples/uor-atlas` and `afflom/atlas-explorer`.

**Proved.** The three descriptions are in one-to-one correspondence. All 256 graph edges go to inner product -1. The scope rotation (order 4) and the context rotation (order 8) preserve every inner product among the 96 roots, so they act as E8 symmetries of the instance. Negation in E8 is the context rotation applied four times.

**Not established.** That any trained language model is a projection of the Atlas (experiments in progress, no result). A topology on the Atlas. Uniqueness of the correspondence (4,608 pairs of symmetries admit one). A theorem connecting the 12,288-cell belt to the E8 instance.

**Verify:** `cd prism-init/atlas-claim && npx prism-code@0.11.8 check --json` in that repository. Expected: 53 declared, 53 proved.

**Content addresses (BLAKE3):** the 96-cell object `b5f1bc9228d25eb73fa62cfc62ff656a31d95f10ac3b542afdb440b863535b47`; the holo with all proofs `729f035f84ad17cc56cb8563ea122b68048afbe323942c8f7ef490f3c7342363`.
"""
SPECIFIC = {
    "UOR-Foundation/lexlean": """## How this repository fits

`examples/uor-atlas` is the E8 object the cells map onto. The instance's 48 classes, four D4 blocks and the 20 inside / 24 outside count are re-proved natively in LexLean 1.2 in atlas-core, and the symmetry count of the instance's 96 roots was computed independently as 9,216 = 2 x 4,608, agreeing with the gauge order here.

## Two things that would help

- `prism-code` 0.11.8 refuses `examples/uor-atlas` (`LLC0103`, unsupported project schema `lexlean/project/2`), and for the same reason cannot use the `artifact` form to bind a data file to a model by its BLAKE3 label. With schema 2 support, the 96-cell table could be a content-addressed artifact inside the model.
- The example was re-checked outside `lexlean verify` by compiling its generated modules one at a time with `lean` under v4.32.2. A plain parallel build exhausted memory on a 28 GB machine. 60 of 86 modules had passed with no failures at the time of writing.
""",
    "UOR-Foundation/f1": """## How this repository fits

`F1Square/Square/AtlasClasses.lean` supplies the byte-class index and the three transforms. atlas-core proves that the 96 classes can be identified with the 96 label vertices and the 96 instance roots so that sigma and tau are E8 symmetries.

## Findings that bear on this repository

- Under that identification, negation in E8 is tau applied four times.
- The edge directions inside a level are sigma and sigma composed with two tau steps. Two tau steps alone are never an edge direction, in any of the 4,608 solutions.
- mu: `mu_order_two` here states the involution on a two-valued quantity. Read as d to 2 - d on the three-valued modality, mu is a symmetry of the label graph and provably not of E8. What is mu in the specification?

## Request

`uor-atlas.md`, which this repository quotes by section, is not published. Could it be added here or linked? It would settle the reading of mu and of the belt.
""",
    "UOR-Foundation/uor-matmul": """## How this repository fits

The canonical instance here, (q, T, O) = (4, 3, 8) with 96 classes, is the parameter set of the unified object.

## Request

`model/authorities.toml` cites two upstream sources that are not published anywhere I could find: TF1, "Formalization of the Transformer over the UOR Atlas", and `UorMatMul.lean`. TF1 is the statement that would make "a transformer over the Atlas" testable. In particular, it would say how the Atlas group acts on a model's representation space, which the deciding experiment needs. Could they be published or linked?

## One note

The kappa label here is SHA-256 over a canonical manifest, while LexLean and `prism-code` use BLAKE3. A single address function across the stack would let one label name the same object everywhere.
""",
    "UOR-Foundation/uor-r4": """## How this repository fits

This repository holds the only prior measurements of E8 and the Atlas on language models that I found (for example `archive/evidence/b3-e8-smollm2-360m-2026-09-29.json` and `archive/labs/e8-orbit-memory-2026-10-11/`). atlas-core's report cites them as mixed, leaning negative, and does not replace them.

## Points of agreement

- `archive/addr_prism_correspondence.md` says content labels "carry no order, no distance". atlas-core proves the same on a toy: an injective address applied to a model alone destroys a projection, and applied to space and model alike it keeps it. Position comes from the structural coordinate; the content address certifies it.
- The archive notes the `atlas-12288` byte classifier is lossy. atlas-core proves it: bytes 0 and 96 share a class.

## Request

The 2026-08-18 audit lists `tf1-pkg/` as an untracked directory, and a later note says it was left out of the consolidation. TF1 is cited by `uor-matmul` and is not published. Could it be published? The four-block decomposition quoted in the issues here (global 1, modality T - 1, context O - 1, interaction (T - 1)(O - 1)) is exactly the kind of named structure the deciding experiment needs.
""",
    "Hologram-Technologies/prism-hologram-ai": """## How this repository fits

The integer-only forward pass described in the conformance rows here would make hidden states bit-identical across machines. That is what would let a hidden state carry a meaningful content address, and it would make the language-model experiment in atlas-core reproducible bit for bit. That experiment currently uses floating-point PyTorch.

## Notes

- Nothing in this repository refers to the Atlas, so this issue is a pointer, not a claim about this code.
- `README.md` and `ENGINE-VERIFICATION.md` still say nothing here downloads, compiles or runs a model, while `CONFORMANCE.md` records integer forward passes for Qwen3, Qwen2.5 and Llama. One of the two is out of date.
- An interface that returns the integer hidden state at a chosen layer and token would be enough to rerun the experiment on this engine.
""",
    "afflom/atlas-explorer": """## How this repository fits

The data embedded in `index.html` (`const D`: the 120 class representatives and the instance's four blocks) is the source of the E8 instance used in atlas-core. The properties it displays are re-proved there natively: 120 classes with 56 neighbours each, 48 classes in four D4 blocks of 12, 20 neighbours inside and 24 outside.

## Findings that may interest you

- The instance's 96 roots have exactly 9,216 symmetries, computed independently, which is 2 x 4,608 and agrees with `gaugeOrderW0`.
- In that group, 4,608 commuting pairs (one of order 4, one of order 8) act freely and can play the scope and context rotations of the byte-class Atlas. Every one gives a correspondence in which the label graph's edges go to inner product -1.
- `atlas-embeddings` is archived, so noting this here: under the vertex and root orderings in its source, its hard-coded `CERTIFIED_EMBEDDING` table sends 52 of 256 edges to inner product -1, and the mirror to the negative root for 32 of 96 vertices. This is from a reconstruction of the orderings, not from running its code, so it deserves a second look by someone who knows the intended orderings.

## Requests

- `uor-atlas.md` and TF1 ("Formalization of the Transformer over the UOR Atlas") are cited by `f1` and `uor-matmul` and are not published. They would settle what the modality reflection is and how the Atlas group is meant to act on a model's representation space.
""",
    "afflom/UOR-Atlas-UTQC": """## How this repository fits

The carrier of 24 classes here is T x O for the same parameters (T, O) = (3, 8) as the unified object, whose 96 cells are q x T x O with q = 4.

## A question this repository may be able to answer

The thesis under test describes the Atlas as a topological space. No source I found defines a topology on the 96 cells. Candidates seen so far: the modal-logic reading on the 24-class carrier in `docs/paper/sections/02_topological_base.tex`; a torus on the 48 x 256 belt (the archived `atlas` repository calls it a toroidal boundary); and the label graph with its path distance. Which is intended, and is it meant to extend from the 24-class carrier to the 96 cells?
""",
}
os.makedirs(os.path.join(R, "work", "issues"), exist_ok=True)
urls = {}
for repo, spec in SPECIFIC.items():
    path = os.path.join(R, "work", "issues", repo.replace("/", "__") + ".md")
    open(path, "w", encoding="utf-8", newline="\n").write(COMMON + "\n" + spec)
    if post:
        r = subprocess.run(["gh", "issue", "create", "--repo", repo, "--title", TITLE, "--body-file", path],
                           capture_output=True, text=True)
        urls[repo] = (r.stdout.strip() or r.stderr.strip())[-200:]
        print(repo, "->", urls[repo], flush=True)
    else:
        print("drafted", path)
if post:
    json.dump(urls, open(os.path.join(R, "work", "issues", "posted.json"), "w"), indent=1)
