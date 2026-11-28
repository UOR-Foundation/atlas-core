"""Generate app/src/E8.lex.tex: the 120 root classes of E8 and the Atlas instance A0,
taken from the data embedded in afflom/atlas-explorer index.html (const D), with every
theorem simulated in Python before it is emitted.

Coordinates are doubled and offset: the Nat c stands for the doubled coordinate c - 2,
so 0..4 stand for -1, -1/2, 0, 1/2, 1.

Usage: gen_e8.py <explorer index.html> <out E8.lex.tex>
"""
import sys, json

html, out_path = sys.argv[1], sys.argv[2]
BS = chr(92)
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
reps = [tuple(r) for r in D["reps"]]
inst = [c for b in D["blocks"] for c in b]
assert len(reps) == 120 and [len(b) for b in D["blocks"]] == [12, 12, 12, 12]

dot = lambda u, v: sum(a * b for a, b in zip(u, v))
# ---- simulate ------------------------------------------------------------
is_root = lambda v: dot(v, v) == 8 and len({x % 2 for x in v}) == 1 and sum(v) % 4 == 0
assert all(is_root(v) for v in reps)
assert all(reps[i] != reps[j] and reps[i] != tuple(-x for x in reps[j]) for i in range(120) for j in range(i))
adj = lambda i, j: i != j and dot(reps[i], reps[j]) != 0
assert all(sum(adj(i, j) for j in range(120)) == 56 for i in range(120))
assert len(set(inst)) == 48 and all(c < 120 for c in inst)
for k in range(48):
    same = [l for l in range(48) if l // 12 == k // 12 and l != k]
    assert sum(not adj(inst[k], inst[l]) for l in same) == 3
    assert sum(adj(inst[k], inst[l]) for l in same) == 8
for c in range(120):
    assert sum(adj(c, x) for x in inst) == (20 if c in inst else 24)
print("simulation passed: 120 roots, degree 56, instance 48, blocks D4, tight 20/24")


# ---- emit ----------------------------------------------------------------
def tree(var, items, lo=0, hi=None):
    hi = len(items) if hi is None else hi
    if hi - lo == 1:
        return items[lo]
    mid = (lo + hi) // 2
    return f"(if ({var} <? {mid}) then {tree(var, items, lo, mid)} else {tree(var, items, mid, hi)})"


F = "abcdefgh"


def loop(kind, name, params, call, term):
    base, op, res = {"all": ("true", "&&", "Bool"), "count": ("0", "+", "Nat")}[kind]
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: %s,\n"
            "  body: (match fuel | Nat.zero => %s | Nat.succ rest => (%s %s (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, res, base, term, op, name, call))


def thm(name, statement):
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: %s,\n  proof: decide{},\n  axioms: []\n}"
            % (name, statement))


def nest(op, terms):
    s = terms[0]
    for t in terms[1:]:
        s = f"({s} {op} {t})"
    return s


pu = [f"(project u {f})" for f in F]
pv = [f"(project v {f})" for f in F]
D_ = []
D_.append("structure{name: V8, type_parameters: [], parameters: [], fields: [%s]}" % ", ".join("{name: %s, type: Nat}" % f for f in F))
D_.append("definition{name: mk, parameters: [%s], result: V8, body: (record V8 {%s})}"
          % (", ".join(f"{f} : Nat" for f in F), ", ".join(f"{f} := {f}" for f in F)))
D_.append("definition{name: rep, parameters: [x : Nat], result: V8, body: %s}"
          % tree("x", ["(mk %s)" % " ".join(str(c + 2) for c in v) for v in reps]))
D_.append("definition{name: instanceClass, parameters: [k : Nat], result: Nat, body: %s}" % tree("k", [str(c) for c in inst]))
D_.append("definition{name: total, parameters: [v : V8], result: Nat, body: %s}" % nest("+", pv))
D_.append("definition{name: product, parameters: [u : V8, v : V8], result: Nat, body: %s}"
          % nest("+", [f"(prim multiply {a} {b} : Nat)" for a, b in zip(pu, pv)]))
D_.append("definition{name: sameParity, parameters: [v : V8], result: Bool, body: %s}"
          % nest("&&", [f"((prim remainder {c} 2 0 : Nat) =? (prim remainder (project v a) 2 0 : Nat))" for c in pv[1:]]))
D_.append("definition{name: isRoot, parameters: [v : V8], result: Bool, body: ((((product v v) + 24) =? (prim multiply 4 (total v) : Nat)) && ((sameParity v) && ((prim remainder (total v) 4 0 : Nat) =? 0)))}")
D_.append("definition{name: orthogonal, parameters: [u : V8, v : V8], result: Bool, body: (((product u v) + 32) =? (prim multiply 2 ((total u) + (total v)) : Nat))}")
D_.append("definition{name: equal, parameters: [u : V8, v : V8], result: Bool, body: %s}" % nest("&&", [f"({a} =? {b})" for a, b in zip(pu, pv)]))
D_.append("definition{name: opposite, parameters: [u : V8, v : V8], result: Bool, body: %s}" % nest("&&", [f"(({a} + {b}) =? 4)" for a, b in zip(pu, pv)]))
D_.append("definition{name: adjacent, parameters: [i : Nat, j : Nat], result: Nat, body: (if (i =? j) then 0 else (if (orthogonal (rep i) (rep j)) then 0 else 1))}")
D_.append(loop("all", "allRoots", "", "", "(isRoot (rep rest))"))
D_.append(loop("all", "distinctBelow", "i : Nat, ", "i ", "((i =? rest) || (not ((equal (rep i) (rep rest)) || (opposite (rep i) (rep rest)))))"))
D_.append(loop("all", "allDistinct", "", "", "(distinctBelow rest 120)"))
D_.append(loop("count", "degree", "i : Nat, ", "i ", "(adjacent i rest)"))
D_.append(loop("all", "allDegree56", "", "", "((degree rest 120) =? 56)"))
D_.append(loop("all", "instanceDiffersBelow", "k : Nat, ", "k ", "((k =? rest) || (not ((instanceClass k) =? (instanceClass rest))))"))
D_.append(loop("all", "instanceDistinct", "", "", "(((instanceClass rest) <? 120) && (instanceDiffersBelow rest 48))"))
D_.append("definition{name: sameBlock, parameters: [k : Nat, l : Nat], result: Bool, body: ((prim quotient k 12 0 : Nat) =? (prim quotient l 12 0 : Nat))}")
D_.append(loop("count", "blockAdjacent", "k : Nat, ", "k ", "(if (sameBlock k rest) then (adjacent (instanceClass k) (instanceClass rest)) else 0)"))
D_.append(loop("count", "blockSize", "k : Nat, ", "k ", "(if (sameBlock k rest) then 1 else 0)"))
D_.append(loop("all", "blocksAreD4", "", "", "(((blockSize rest 48) =? 12) && ((blockAdjacent rest 48) =? 8))"))
D_.append(loop("count", "insideDegree", "c : Nat, ", "c ", "(adjacent c (instanceClass rest))"))
D_.append(loop("count", "memberCount", "c : Nat, ", "c ", "(if (c =? (instanceClass rest)) then 1 else 0)"))
D_.append(loop("all", "instanceTight", "", "", "((insideDegree rest 48) =? (if ((memberCount rest 48) =? 1) then 20 else 24))"))

T = [
    thm("e8_all_120_representatives_are_roots", "((allRoots 120) = true)"),
    thm("e8_the_120_classes_are_distinct", "((allDistinct 120) = true)"),
    thm("e8_every_class_has_56_neighbours", "((allDegree56 120) = true)"),
    thm("atlas_instance_has_48_distinct_classes", "((instanceDistinct 48) = true)"),
    thm("atlas_blocks_are_four_d4_blocks_of_12", "((blocksAreD4 48) = true)"),
    thm("atlas_instance_is_tight_20_inside_24_outside", "((instanceTight 120) = true)"),
]
head = [BS + "begin{lexlean}{E8}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(D_ + T) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(D_), "definitions", len(T), "theorems")
