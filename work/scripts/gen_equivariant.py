"""Generate app/src/Equivariant.lex.tex: the resolution of the conflict between the two bridges.

One identification of the 96 byte classes with the 96 label vertices, and one map onto the 96
roots of the E8 instance, under which
  - every edge of the label graph goes to inner product -1,
  - sigma (scope rotation) and tau (context rotation) preserve every inner product,
    so they act on E8 as symmetries of the instance,
  - negation in E8 is tau applied four times (the half-turn of the context),
  - mu, read as d -> 2 - d, is a symmetry of the graph and is NOT a symmetry of E8.
Edges inside a level join a class to its sigma-neighbours and to its sigma.tau^2-neighbours.
Every theorem is simulated in Python before it is emitted. Also writes the content-addressed
manifest of the unified object.

Usage: gen_equivariant.py <equivariant2_byE.json> <explorer index.html> <out .lex.tex> <manifest.json>
"""
import sys, json

src, html, out_path, manifest_path = sys.argv[1:5]
BS = chr(92)
KEY = "((1, 0), (1, 2), (3, 0), (3, 6))"
sol = json.load(open(src))[KEY]
assert sol["negation_is"] == ["tau^4"]
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
inst = [tuple(D["reps"][c]) for b in D["blocks"] for c in b]
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
neg = lambda v: tuple(-x for x in v)
gray = [0, 1, 3, 2]
H, Dm, L = (lambda c: c // 24), (lambda c: (c // 8) % 3), (lambda c: c % 8)
img = [tuple(sol["phi"]["%d,%d,%d" % (H(c), Dm(c), L(c))]) for c in range(96)]


def vertex2(c):
    k = L(c) // 2
    x = (H(c) + 4 - k) % 4
    return ((gray[x] * 4 + gray[k]) * 2 + L(c) % 2) * 3 + Dm(c)


sigma = lambda c: (c + 24) % 96
tau = lambda c: c - c % 8 + (c % 8 + 1) % 8
mu = lambda c: c - 8 * Dm(c) + 8 * (2 - Dm(c))
tau4 = lambda c: tau(tau(tau(tau(c))))


def edge(i, j):
    di, dj, bi, bj = i % 3, j % 3, i // 3, j // 3
    if bi % 2 != bj % 2:
        return False
    hi, hj = bi // 2, bj // 2
    ham = sum(((hi >> k) & 1) != ((hj >> k) & 1) for k in range(4))
    return (di == dj and ham == 1) or (hi == hj and ((di == 1) != (dj == 1)))


R = range(96)
is_root = lambda v: dot(v, v) == 8 and len({x % 2 for x in v}) == 1 and sum(v) % 4 == 0
assert sorted(vertex2(c) for c in R) == list(R)
E = [(a, b) for a in R for b in R if edge(vertex2(a), vertex2(b))]
assert len(E) == 512
for f in (sigma, tau, mu):
    assert all(edge(vertex2(a), vertex2(b)) == edge(vertex2(f(a)), vertex2(f(b))) for a in R for b in R)
assert all(is_root(v) for v in img) and len(set(img)) == 96
assert all(r in img and neg(r) in img for r in inst)
assert all(dot(img[a], img[b]) == -4 for a, b in E)
for f in (sigma, tau):
    assert all(dot(img[f(a)], img[f(b)]) == dot(img[a], img[b]) for a in R for b in R)
assert all(img[tau4(c)] == neg(img[c]) for c in R)
mu_bad = sum(dot(img[mu(a)], img[mu(b)]) != dot(img[a], img[b]) for a in R for b in R)
assert mu_bad > 0
print("simulation passed: bijections; 256 edges at -1; sigma and tau preserve all inner products; negation = tau^4; mu breaks %d of 9216 pairs" % mu_bad)


def tree(var, items, lo=0, hi=None):
    hi = len(items) if hi is None else hi
    if hi - lo == 1:
        return items[lo]
    mid = (lo + hi) // 2
    return f"(if ({var} <? {mid}) then {tree(var, items, lo, mid)} else {tree(var, items, mid, hi)})"


def loop(kind, name, params, call, term):
    base, op, res = {"all": ("true", "&&", "Bool"), "any": ("false", "||", "Bool"), "count": ("0", "+", "Nat")}[kind]
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: %s,\n"
            "  body: (match fuel | Nat.zero => %s | Nat.succ rest => (%s %s (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, res, base, term, op, name, call))


def thm(name, statement):
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: %s,\n  proof: decide{},\n  axioms: []\n}"
            % (name, statement))


def same(a, b):
    return f"(({a} && {b}) || ((not {a}) && (not {b})))"


d = []
d.append("definition{name: image, parameters: [c : Nat], result: E8::V8, body: %s}"
         % tree("c", ["(E8::mk %s)" % " ".join(str(x + 2) for x in v) for v in img]))
d.append("definition{name: half, parameters: [c : Nat], result: Nat, body: (prim quotient (Classes::context c) 2 0 : Nat)}")
d.append("definition{name: turn, parameters: [c : Nat], result: Nat, body: (prim remainder (prim subtract ((Classes::scope c) + 4) (half c) : Nat) 4 0 : Nat)}")
d.append("definition{name: vertex, parameters: [c : Nat], result: Nat, body: ((prim multiply ((prim multiply ((prim multiply (Classes::gray (turn c)) 4 : Nat) + (Classes::gray (half c))) 2 : Nat) + (prim remainder (Classes::context c) 2 0 : Nat)) 3 : Nat) + (Classes::modality c))}")
d.append("definition{name: halfTurn, parameters: [c : Nat], result: Nat, body: (Classes::tau (Classes::tau (Classes::tau (Classes::tau c))))}")
d.append("definition{name: sameProduct, parameters: [u : E8::V8, v : E8::V8, s : E8::V8, t : E8::V8], result: Bool, body: (((E8::product u v) + (prim multiply 2 ((E8::total s) + (E8::total t)) : Nat)) =? ((E8::product s t) + (prim multiply 2 ((E8::total u) + (E8::total v)) : Nat)))}")
d.append(loop("all", "vertexDiffersBelow", "c : Nat, ", "c ", "((c =? rest) || (not ((vertex c) =? (vertex rest))))"))
d.append(loop("all", "vertexIsBijection", "", "", "(((vertex rest) <? 96) && (vertexDiffersBelow rest 96))"))
d.append(loop("all", "imagesAreRoots", "", "", "(E8::isRoot (image rest))"))
d.append(loop("all", "imageDiffersBelow", "c : Nat, ", "c ", "((c =? rest) || (not (E8::equal (image c) (image rest))))"))
d.append(loop("all", "injective", "", "", "(imageDiffersBelow rest 96)"))
d.append(loop("any", "hits", "v : E8::V8, ", "v ", "(E8::equal (image rest) v)"))
d.append(loop("any", "hitsOpposite", "v : E8::V8, ", "v ", "(E8::opposite (image rest) v)"))
d.append(loop("all", "coversInstance", "", "", "((hits (E8::rep (E8::instanceClass rest)) 96) && (hitsOpposite (E8::rep (E8::instanceClass rest)) 96))"))
d.append(loop("count", "edgeCountBelow", "a : Nat, ", "a ", "(if (Bridge::atlasEdge (vertex a) (vertex rest)) then 1 else 0)"))
d.append(loop("count", "edgeCount", "", "", "(edgeCountBelow rest 96)"))
d.append(loop("all", "edgesKeptBelow", "a : Nat, ", "a ", "((not (Bridge::atlasEdge (vertex a) (vertex rest))) || (Bridge::minusOne (image a) (image rest)))"))
d.append(loop("all", "edgesKept", "", "", "(edgesKeptBelow rest 96)"))
for n in ("sigma", "tau", "mu"):
    d.append(loop("all", f"{n}GraphBelow", "a : Nat, ", "a ",
                  same("(Bridge::atlasEdge (vertex a) (vertex rest))", f"(Bridge::atlasEdge (vertex (Classes::{n} a)) (vertex (Classes::{n} rest)))")))
    d.append(loop("all", f"{n}KeepsGraph", "", "", f"({n}GraphBelow rest 96)"))
    d.append(loop("all", f"{n}ProductBelow", "a : Nat, ", "a ",
                  f"(sameProduct (image a) (image rest) (image (Classes::{n} a)) (image (Classes::{n} rest)))"))
    d.append(loop("all", f"{n}KeepsProducts", "", "", f"({n}ProductBelow rest 96)"))
d.append(loop("all", "negationIsHalfTurn", "", "", "(E8::opposite (image rest) (image (halfTurn rest)))"))

t = [
    thm("classes_and_vertices_are_in_bijection", "((vertexIsBijection 96) = true)"),
    thm("the_three_transforms_are_symmetries_of_the_graph", "((((sigmaKeepsGraph 96) && (tauKeepsGraph 96)) && (muKeepsGraph 96)) = true)"),
    thm("the_graph_has_256_edges", "((edgeCount 96) = 512)"),
    thm("the_map_is_a_bijection_onto_the_48_class_instance", "((((imagesAreRoots 96) && (injective 96)) && (coversInstance 48)) = true)"),
    thm("every_edge_goes_to_inner_product_minus_one", "((edgesKept 96) = true)"),
    thm("sigma_preserves_every_inner_product", "((sigmaKeepsProducts 96) = true)"),
    thm("tau_preserves_every_inner_product", "((tauKeepsProducts 96) = true)"),
    thm("negation_is_the_half_turn_of_the_context", "((negationIsHalfTurn 96) = true)"),
    thm("the_modality_reflection_does_not_preserve_inner_products", "((muKeepsProducts 96) = false)"),
]
head = [BS + "begin{lexlean}{Equivariant}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{Bridge}", BS + "importmodule{Classes}", BS + "importmodule{E8}",
        BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(d), "definitions", len(t), "theorems")

# ---- the content-addressed manifest of the unified object ---------------------------------
import blake3

canon = lambda o: json.dumps(o, sort_keys=True, separators=(",", ":")).encode()
label = lambda o: "blake3:" + blake3.blake3(canon(o)).hexdigest()
cells = []
for c in R:
    v = vertex2(c)
    bits, step = v // 3, v % 3
    cube, side = bits // 2, bits % 2
    rec = {"class": c, "scope": H(c), "modality": Dm(c), "context": L(c), "vertex": v,
           "label": {"e1": (cube >> 3) & 1, "e2": (cube >> 2) & 1, "e3": (cube >> 1) & 1, "e6": cube & 1, "e7": side, "d45": step - 1},
           "root_doubled": list(img[c])}
    cells.append({"coordinate": rec, "address": label(rec)})
body = {"spec": "atlas-core/draft-1", "parameters": {"q": 4, "T": 3, "O": 8}, "cells": cells}
manifest = {"address": label(body), "object": body}
open(manifest_path, "w", encoding="utf-8", newline="\n").write(json.dumps(manifest, sort_keys=True, indent=1))
print("manifest", manifest["address"], "cells", len(cells), "distinct cell addresses", len({x["address"] for x in cells}))
