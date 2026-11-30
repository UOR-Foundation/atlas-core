"""Write Anchors.lex.tex: every cell is recovered exactly from its 96 inner products with the cells.
In true coordinates the statement is: sum over cells c of <x, c> * c = 96 * x.
The app stores coordinates shifted by 2 and has no negative numbers, so the same identity is stated as
  sum over c of (P(x, c) + 40) * C_i  =  96 * X_i + 384 * T(x) + 7680
where capitals are the stored values, P is the stored product and T the stored total. Simulated here first. Integers only.
Usage: gen_anchors.py <atlas-core.json> <out Anchors.lex.tex>"""
import json, sys
BS = chr(92)
cells = json.load(open(sys.argv[1], encoding="utf-8"))["object"]["cells"]
A = [[v + 2 for v in c["coordinate"]["root_doubled"]] for c in cells]
for x in A:
    for i in range(8):
        assert sum((sum(p * q for p, q in zip(x, c)) + 40) * c[i] for c in A) == 96 * x[i] + 384 * sum(x) + 7680
    t = [v - 2 for v in x]
    assert [sum(sum(p * (q - 2) for p, q in zip(t, c)) * (c[i] - 2) for c in A) for i in range(8)] == [96 * v for v in t]
print("simulated: identity holds for all 96 cells and 8 coordinates")
d, t = [], []
for f in "abcdefgh":
    d.append("definition{\n  name: weighted_%s,\n  parameters: [x : Nat, fuel : Nat],\n  result: Nat,\n  body: (match fuel | Nat.zero => 0 | Nat.succ rest => ((prim multiply ((E8::product (Equivariant::image x) (Equivariant::image rest)) + 40) (project (Equivariant::image rest) %s) : Nat) + (weighted_%s x rest))),\n  recursive_argument: fuel\n}" % (f, f, f))
    d.append("definition{name: recovered_%s, parameters: [x : Nat], result: Bool, body: ((weighted_%s x 96) =? (((prim multiply 96 (project (Equivariant::image x) %s) : Nat) + (prim multiply 384 (E8::total (Equivariant::image x)) : Nat)) + 7680))}" % (f, f, f))
    d.append("definition{\n  name: recoveredFrom_%s,\n  parameters: [start : Nat, fuel : Nat],\n  result: Bool,\n  body: (match fuel | Nat.zero => true | Nat.succ rest => ((recovered_%s (start + rest)) && (recoveredFrom_%s start rest))),\n  recursive_argument: fuel\n}" % (f, f, f))
    for lo in (0, 24, 48, 72):
        t.append("theorem{\n  name: coordinate_%s_of_cells_%d_to_%d_is_recovered_from_the_96_inner_products,\n  parameters: [],\n  statement: ((recoveredFrom_%s %d 24) = true),\n  proof: decide{},\n  axioms: []\n}" % (f, lo, lo + 23, f, lo))
head = [BS + "begin{lexlean}{Anchors}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}", BS + "useglossary{prism.arch@1.0.0}",
        BS + "importmodule{E8}", BS + "importmodule{Equivariant}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + BS + "end{semanticmodule}\n" + BS + "end{lexlean}\n")
print("wrote", len(t), "theorems")
