"""Generate app/src/Bridge.lex.tex: a map from the 96-vertex Atlas (atlas-embeddings)
onto the 96 roots of the 48-class E8 instance A0 (atlas-explorer), with every theorem
simulated in Python before it is emitted.

The Atlas graph is not a table here: adjacency is computed in LexLean from the vertex
number by the same rule as atlas-embeddings src/atlas/mod.rs. Only the map is a table.
Coordinates: doubled, offset by 2 (as in E8.lex.tex).

Usage: gen_bridge.py <map json from bridge_solve.py> <explorer index.html> <out Bridge.lex.tex>
"""
import sys, json

mp, html, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
BS = chr(92)
phi = [tuple(v) for v in json.load(open(mp))["phi"]]
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
inst = [tuple(D["reps"][c]) for b in D["blocks"] for c in b]
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
neg = lambda v: tuple(-x for x in v)

# ---- the Atlas graph two ways: from labels (the repo's rule) and from arithmetic (the LexLean rule)
labels = [(e1, e2, e3, d, e6, e7) for e1 in (0, 1) for e2 in (0, 1) for e3 in (0, 1)
          for e6 in (0, 1) for e7 in (0, 1) for d in (-1, 0, 1)]
index = {l: i for i, l in enumerate(labels)}


def neighbours(l):
    e1, e2, e3, d, e6, e7 = l
    f4 = 0 if d in (-1, 1) else 1
    f5 = 0 if d in (-1, 1) else -1
    return {(1 - e1, e2, e3, d, e6, e7), (e1, 1 - e2, e3, d, e6, e7), (e1, e2, 1 - e3, d, e6, e7),
            (e1, e2, e3, f4, e6, e7), (e1, e2, e3, f5, e6, e7), (e1, e2, e3, d, 1 - e6, e7)} - {l}


adj_labels = [{index[n] for n in neighbours(l)} for l in labels]


def adj_arith(i, j):
    di, dj, bi, bj = i % 3, j % 3, i // 3, j // 3
    if bi % 2 != bj % 2:
        return False
    hi, hj = bi // 2, bj // 2
    ham = sum(((hi >> k) & 1) != ((hj >> k) & 1) for k in range(4))
    dstep = (di == 1) != (dj == 1)
    return (di == dj and ham == 1) or (hi == hj and dstep)


assert all(adj_arith(i, j) == (j in adj_labels[i]) for i in range(96) for j in range(96))
mirror = lambda i: i + 3 if (i // 3) % 2 == 0 else i - 3
assert all(labels[mirror(i)] == labels[i][:5] + (1 - labels[i][5],) for i in range(96))

# ---- simulate the theorems
is_root = lambda v: dot(v, v) == 8 and len({x % 2 for x in v}) == 1 and sum(v) % 4 == 0
assert all(is_root(v) for v in phi) and len(set(phi)) == 96
deg = [sum(adj_arith(i, j) for j in range(96)) for i in range(96)]
assert sum(deg) == 512 and set(deg) == {5, 6}
assert all(dot(phi[i], phi[j]) == -4 for i in range(96) for j in range(96) if adj_arith(i, j))
assert all(phi[mirror(i)] == neg(phi[i]) for i in range(96))
assert all(r in phi and neg(r) in phi for r in inst)
m1 = [sum(dot(phi[i], phi[j]) == -4 for j in range(96)) for i in range(96)]
assert set(m1) == {20}
print("simulation passed: 96 roots, injective, 256 edges all at inner product -1, mirror = negation, image = instance A0, 20 partners each")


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


def bit(x, k):
    return f"(prim remainder (prim quotient {x} {2 ** k} 0 : Nat) 2 0 : Nat)"


def differs(k):
    return f"(if ({bit('x', k)} =? {bit('y', k)}) then 0 else 1)"


d = []
d.append("definition{name: image, parameters: [i : Nat], result: E8::V8, body: %s}"
         % tree("i", ["(E8::mk %s)" % " ".join(str(c + 2) for c in v) for v in phi]))
d.append("definition{name: step, parameters: [i : Nat], result: Nat, body: (prim remainder i 3 0 : Nat)}")
d.append("definition{name: bits, parameters: [i : Nat], result: Nat, body: (prim quotient i 3 0 : Nat)}")
d.append("definition{name: side, parameters: [i : Nat], result: Nat, body: (prim remainder (bits i) 2 0 : Nat)}")
d.append("definition{name: cube, parameters: [i : Nat], result: Nat, body: (prim quotient (bits i) 2 0 : Nat)}")
d.append("definition{name: oneFlip, parameters: [x : Nat, y : Nat], result: Bool, body: (((%s + %s) + (%s + %s)) =? 1)}"
         % tuple(differs(k) for k in range(4)))
d.append("definition{name: oneStep, parameters: [x : Nat, y : Nat], result: Bool, body: (((x =? 1) && (not (y =? 1))) || ((y =? 1) && (not (x =? 1))))}")
d.append("definition{name: atlasEdge, parameters: [i : Nat, j : Nat], result: Bool, body: (((side i) =? (side j)) && ((((step i) =? (step j)) && (oneFlip (cube i) (cube j))) || (((cube i) =? (cube j)) && (oneStep (step i) (step j)))))}")
d.append("definition{name: mirror, parameters: [i : Nat], result: Nat, body: (if ((side i) =? 0) then (i + 3) else (prim subtract i 3 : Nat))}")
d.append("definition{name: minusOne, parameters: [u : E8::V8, v : E8::V8], result: Bool, body: (((E8::product u v) + 36) =? (prim multiply 2 ((E8::total u) + (E8::total v)) : Nat))}")
d.append(loop("all", "imagesAreRoots", "", "", "(E8::isRoot (image rest))"))
d.append(loop("all", "differsBelow", "i : Nat, ", "i ", "((i =? rest) || (not (E8::equal (image i) (image rest))))"))
d.append(loop("all", "injective", "", "", "(differsBelow rest 96)"))
d.append(loop("count", "degree", "i : Nat, ", "i ", "(if (atlasEdge i rest) then 1 else 0)"))
d.append(loop("count", "degreeSum", "", "", "(degree rest 96)"))
d.append(loop("all", "degreesFiveOrSix", "", "", "(((degree rest 96) =? 5) || ((degree rest 96) =? 6))"))
d.append(loop("all", "edgesKeptBelow", "i : Nat, ", "i ", "((not (atlasEdge i rest)) || (minusOne (image i) (image rest)))"))
d.append(loop("all", "edgesKept", "", "", "(edgesKeptBelow rest 96)"))
d.append(loop("all", "mirrorIsNegation", "", "", "(E8::opposite (image rest) (image (mirror rest)))"))
d.append(loop("any", "hits", "v : E8::V8, ", "v ", "(E8::equal (image rest) v)"))
d.append(loop("any", "hitsOpposite", "v : E8::V8, ", "v ", "(E8::opposite (image rest) v)"))
d.append(loop("all", "coversInstance", "", "", "((hits (E8::rep (E8::instanceClass rest)) 96) && (hitsOpposite (E8::rep (E8::instanceClass rest)) 96))"))
d.append(loop("count", "partners", "i : Nat, ", "i ", "(if (minusOne (image i) (image rest)) then 1 else 0)"))
d.append(loop("all", "twentyPartners", "", "", "((partners rest 96) =? 20)"))

t = [
    thm("atlas_graph_has_256_edges_and_degrees_five_or_six", "((((degreeSum 96) =? 512) && (degreesFiveOrSix 96)) = true)"),
    thm("bridge_images_are_e8_roots", "((imagesAreRoots 96) = true)"),
    thm("bridge_is_injective", "((injective 96) = true)"),
    thm("bridge_sends_every_edge_to_inner_product_minus_one", "((edgesKept 96) = true)"),
    thm("bridge_sends_the_mirror_to_the_negative_root", "((mirrorIsNegation 96) = true)"),
    thm("bridge_image_is_exactly_the_48_class_instance", "((coversInstance 48) = true)"),
    thm("bridge_is_not_induced_every_image_root_has_20_partners", "((twentyPartners 96) = true)"),
]
head = [BS + "begin{lexlean}{Bridge}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{E8}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(d), "definitions", len(t), "theorems")
