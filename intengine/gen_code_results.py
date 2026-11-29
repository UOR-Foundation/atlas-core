"""Turn the code test's raw counts into a LexLean module, so that Lean's kernel applies the sealed
rules (CodeRules.lex.tex) and states the verdict. Integers only.
Usage: gen_code_results.py <out CodeResults.lex.tex> <result json> [<result json> ...]
"""
import sys, json

out_path, files = sys.argv[1], sys.argv[2:]
BS = chr(92)
runs = [json.load(open(f, encoding="utf-8")) for f in files]
d, t = [], []
names = {0: "supported", 1: "refuted", 3: "not interpreted", 4: "inconclusive"}
opens = supp = empt = 0
beats = lambda a, o, n: 5 * n + 100 * o <= 100 * a
for i, r in enumerate(runs):
    h, n = r["hits"], r["swaps"]
    gate = (3 * n <= 10 * h["self"]) and (10 * h["scramble"] < h["self"])
    sup = all(beats(h["atlas"], h[k], n) for k in ("decoy", "turned", "random", "fitted"))
    emp = (not beats(h["atlas"], h["decoy"], n)) and (not beats(h["atlas"], h["turned"], n))
    opens += gate
    supp += gate and sup
    empt += gate and emp
    d.append("definition{name: gate%d, parameters: [], result: Bool, body: (CodeRules::modelGate %d %d %d)}" % (i, h["self"], h["scramble"], n))
    d.append("definition{name: supports%d, parameters: [], result: Bool, body: ((gate%d) && (CodeRules::modelSupports %d %d %d %d %d %d))}"
             % (i, i, h["atlas"], h["decoy"], h["turned"], h["random"], h["fitted"], n))
    d.append("definition{name: empty%d, parameters: [], result: Bool, body: ((gate%d) && (CodeRules::modelEmpty %d %d %d %d))}"
             % (i, i, h["atlas"], h["decoy"], h["turned"], n))
    t.append("theorem{\n  name: model_%d_gate_support_and_emptiness,\n  parameters: [],\n  statement: ((((if (gate%d) then 1 else 0) =? %d) && (((if (supports%d) then 1 else 0) =? %d) && ((if (empty%d) then 1 else 0) =? %d))) = true),\n  proof: decide{},\n  axioms: []\n}"
             % (i, i, int(gate), i, int(gate and sup), i, int(gate and emp)))
    print("model %d (%s): swaps %d hits %s | gate %s supports %s empty %s" % (i, r["model"].split("/")[-1], n, h, gate, gate and sup, gate and emp))


def total(prefix):
    e = "(if (%s0) then 1 else 0)" % prefix
    for i in range(1, len(runs)):
        e = "(%s + (if (%s%d) then 1 else 0))" % (e, prefix, i)
    return e


d.append("definition{name: openModels, parameters: [], result: Nat, body: %s}" % total("gate"))
d.append("definition{name: supportingModels, parameters: [], result: Nat, body: %s}" % total("supports"))
d.append("definition{name: emptyModels, parameters: [], result: Nat, body: %s}" % total("empty"))
d.append("definition{name: outcome, parameters: [], result: Nat, body: (CodeRules::verdict (openModels) (supportingModels) (emptyModels))}")
v = 3 if opens < 2 else (0 if supp >= 2 else (1 if opens <= empt else 4))
t.append("theorem{\n  name: the_verdict_on_the_code_hypothesis,\n  parameters: [],\n  statement: (((((openModels) =? %d) && ((supportingModels) =? %d)) && (((emptyModels) =? %d) && ((outcome) =? %d))) = true),\n  proof: decide{},\n  axioms: []\n}"
         % (opens, supp, empt, v))
print("open %d supporting %d empty %d -> verdict %d (%s)" % (opens, supp, empt, v, names[v]))
head = [BS + "begin{lexlean}{CodeResults}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{CodeRules}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path)
