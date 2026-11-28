"""Generate app/src/Classes.lex.tex: an identification of the 96 byte classes of the Atlas
specification (scope h < 4, modality d < 3, context l < 8; index 24h + 8d + l, as in
f1 AtlasClasses.lean) with the 96 vertices of the label graph, under which the three
transforms of the specification act as symmetries of the graph.

Transforms on classes (f1 AtlasClasses.lean section 3):
  sigma  rotates the scope:   h -> h + 1 mod 4      (order 4)
  tau    rotates the context: l -> l + 1 mod 8      (order 8)
  mu     reflects the modality. The f1 file states only that it is an involution; it is
         read here as d -> 2 - d, the reflection of three values that fixes the middle one.
The identification: side = l mod 2, cube = gray(h) * 4 + gray(l div 2), step = d.
Every theorem is simulated in Python before it is emitted.
Usage: gen_classes.py <out Classes.lex.tex>
"""
import sys

out_path = sys.argv[1]
BS = chr(92)
gray = [0, 1, 3, 2]


def vertex(c):
    h, d, l = c // 24, (c // 8) % 3, c % 8
    return ((gray[h] * 4 + gray[l // 2]) * 2 + l % 2) * 3 + d


sigma = lambda c: (c + 24) % 96
tau = lambda c: c - c % 8 + (c % 8 + 1) % 8
mu = lambda c: c - 8 * ((c // 8) % 3) + 8 * (2 - (c // 8) % 3)


def edge(i, j):
    di, dj, bi, bj = i % 3, j % 3, i // 3, j // 3
    if bi % 2 != bj % 2:
        return False
    hi, hj = bi // 2, bj // 2
    ham = sum(((hi >> k) & 1) != ((hj >> k) & 1) for k in range(4))
    return (di == dj and ham == 1) or (hi == hj and ((di == 1) != (dj == 1)))


assert sorted(vertex(c) for c in range(96)) == list(range(96))
for name, f, order in (("sigma", sigma, 4), ("tau", tau, 8), ("mu", mu, 2)):
    assert sorted(f(c) for c in range(96)) == list(range(96))
    g = lambda c: c
    for c in range(96):
        x = c
        for _ in range(order):
            x = f(x)
        assert x == c
    assert all(edge(vertex(a), vertex(b)) == edge(vertex(f(a)), vertex(f(b))) for a in range(96) for b in range(96)), name
fixed = sum(1 for c in range(96) for a in range(4) for b in range(8) if (a, b) != (0, 0)
            and (lambda x: x == c)(__import__("functools").reduce(lambda x, _: tau(x), range(b), __import__("functools").reduce(lambda x, _: sigma(x), range(a), c))))
assert fixed == 0
inv = {vertex(c): c for c in range(96)}
mirror = lambda i: i + 3 if (i // 3) % 2 == 0 else i - 3
commuting = sum(vertex(tau(inv[mirror(vertex(c))])) == mirror(vertex(tau(c))) for c in range(96))
assert commuting == 0
print("simulation passed: bijection; sigma, tau, mu are graph symmetries of orders 4, 8, 2; sigma and tau move every class")


def loop(kind, name, params, call, term):
    base, op, res = {"all": ("true", "&&", "Bool"), "count": ("0", "+", "Nat")}[kind]
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: %s,\n"
            "  body: (match fuel | Nat.zero => %s | Nat.succ rest => (%s %s (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, res, base, term, op, name, call))


def thm(name, statement):
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: %s,\n  proof: decide{},\n  axioms: []\n}"
            % (name, statement))


def same(a, b):
    return f"(({a} && {b}) || ((not {a}) && (not {b})))"


d = []
d.append("definition{name: scope, parameters: [c : Nat], result: Nat, body: (prim quotient c 24 0 : Nat)}")
d.append("definition{name: modality, parameters: [c : Nat], result: Nat, body: (prim remainder (prim quotient c 8 0 : Nat) 3 0 : Nat)}")
d.append("definition{name: context, parameters: [c : Nat], result: Nat, body: (prim remainder c 8 0 : Nat)}")
d.append("definition{name: gray, parameters: [x : Nat], result: Nat, body: (if (x =? 2) then 3 else (if (x =? 3) then 2 else x))}")
d.append("definition{name: vertex, parameters: [c : Nat], result: Nat, body: ((prim multiply (((prim multiply ((prim multiply (gray (scope c)) 4 : Nat) + (gray (prim quotient (context c) 2 0 : Nat))) 2 : Nat) + (prim remainder (context c) 2 0 : Nat))) 3 : Nat) + (modality c))}"
         .replace("(((prim multiply ((prim multiply (gray (scope c)) 4 : Nat) + (gray (prim quotient (context c) 2 0 : Nat))) 2 : Nat) + (prim remainder (context c) 2 0 : Nat)))",
                  "((prim multiply ((prim multiply (gray (scope c)) 4 : Nat) + (gray (prim quotient (context c) 2 0 : Nat))) 2 : Nat) + (prim remainder (context c) 2 0 : Nat))"))
d.append("definition{name: sigma, parameters: [c : Nat], result: Nat, body: (prim remainder (c + 24) 96 0 : Nat)}")
d.append("definition{name: tau, parameters: [c : Nat], result: Nat, body: ((prim subtract c (context c) : Nat) + (prim remainder ((context c) + 1) 8 0 : Nat))}")
d.append("definition{name: mu, parameters: [c : Nat], result: Nat, body: ((prim subtract c (prim multiply 8 (modality c) : Nat) : Nat) + (prim multiply 8 (prim subtract 2 (modality c) : Nat) : Nat))}")
d.append(loop("all", "vertexDiffersBelow", "c : Nat, ", "c ", "((c =? rest) || (not ((vertex c) =? (vertex rest))))"))
d.append(loop("all", "vertexIsBijection", "", "", "(((vertex rest) <? 96) && (vertexDiffersBelow rest 96))"))
for n in ("sigma", "tau", "mu"):
    d.append(loop("all", f"{n}KeepsBelow", "a : Nat, ", "a ",
                  same("(Bridge::atlasEdge (vertex a) (vertex rest))", f"(Bridge::atlasEdge (vertex ({n} a)) (vertex ({n} rest)))")))
    d.append(loop("all", f"{n}KeepsEdges", "", "", f"({n}KeepsBelow rest 96)"))
d.append(loop("all", "ordersHold", "", "",
              "((((sigma (sigma (sigma (sigma rest)))) =? rest) && ((tau (tau (tau (tau (tau (tau (tau (tau rest)))))))) =? rest)) && (((mu (mu rest)) =? rest) && ((not ((sigma rest) =? rest)) && (not ((tau rest) =? rest)))))"))

d.append(loop("count", "classOf", "v : Nat, ", "v ", "(if ((vertex rest) =? v) then rest else 0)"))
d.append(loop("count", "tauMirrorAgreements", "", "", "(if ((vertex (tau (classOf (Bridge::mirror (vertex rest)) 96))) =? (Bridge::mirror (vertex (tau rest)))) then 1 else 0)"))
t = [
    thm("classes_and_vertices_are_in_bijection", "((vertexIsBijection 96) = true)"),
    thm("sigma_is_a_symmetry_of_the_atlas_graph", "((sigmaKeepsEdges 96) = true)"),
    thm("tau_is_a_symmetry_of_the_atlas_graph", "((tauKeepsEdges 96) = true)"),
    thm("mu_is_a_symmetry_of_the_atlas_graph", "((muKeepsEdges 96) = true)"),
    thm("tau_commutes_with_the_mirror_on_no_class", "((tauMirrorAgreements 96) = 0)"),
    thm("the_transforms_have_orders_four_eight_and_two", "((ordersHold 96) = true)"),
]
head = [BS + "begin{lexlean}{Classes}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{Bridge}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(d), "definitions", len(t), "theorems")
