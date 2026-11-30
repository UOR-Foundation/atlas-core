"""Turn the raw counts of the configuration and block tests into a LexLean module, so that Lean's kernel applies
the sealed rules (StructureRules.lex.tex, with the verdict function of CodeRules.lex.tex). Integers only.
Usage: gen_structure_results.py <out StructureResults.lex.tex> <result json> <result json>"""
import sys, json
out, files = sys.argv[1], sys.argv[2:]
BS = chr(92)
runs = [json.load(open(f, encoding="utf-8")) for f in files]
names = {0: "supported", 1: "refuted", 3: "not interpreted", 4: "inconclusive"}
d, t = [], []
for q, label in (("q5", "configuration"), ("q7", "blocks")):
    sup = ordi = 0
    for i, r in enumerate(runs):
        a1, n1, a2, n2 = r[q]["one"]["ahead"], r[q]["one"]["nulls"], r[q]["two"]["ahead"], r[q]["two"]["nulls"]
        s = (100 * a1 < n1) and (100 * a2 < n2)
        o = (n1 <= 10 * a1) or (n2 <= 10 * a2)
        sup += s
        ordi += o
        d.append("definition{name: %sSupports%d, parameters: [], result: Bool, body: (StructureRules::modelSupports %d %d %d %d)}" % (label, i, a1, n1, a2, n2))
        d.append("definition{name: %sOrdinary%d, parameters: [], result: Bool, body: (StructureRules::modelOrdinary %d %d %d %d)}" % (label, i, a1, n1, a2, n2))
        print("%s, model %d (%s): ahead %d of %d and %d of %d | supports %s ordinary %s" % (label, i, r["source"], a1, n1, a2, n2, s, o))
    tot = lambda p: " + ".join("(if (%s%s%d) then 1 else 0)" % (label, p, i) for i in range(len(runs)))
    d.append("definition{name: %sSupporting, parameters: [], result: Nat, body: (%s)}" % (label, tot("Supports")))
    d.append("definition{name: %sOrdinaryCount, parameters: [], result: Nat, body: (%s)}" % (label, tot("Ordinary")))
    d.append("definition{name: %sVerdict, parameters: [], result: Nat, body: (CodeRules::verdict %d (%sSupporting) (%sOrdinaryCount))}" % (label, len(runs), label, label))
    v = 3 if len(runs) < 2 else (0 if sup >= 2 else (1 if len(runs) <= ordi else 4))
    t.append("theorem{\n  name: the_verdict_on_the_%s_question,\n  parameters: [],\n  statement: (((((%sSupporting) =? %d) && ((%sOrdinaryCount) =? %d)) && ((%sVerdict) =? %d)) = true),\n  proof: decide{},\n  axioms: []\n}" % (label, label, sup, label, ordi, label, v))
    print("%s: supporting %d, ordinary %d -> verdict %d (%s)" % (label, sup, ordi, v, names[v]))
    if q == "q5":
        runs_sym = v == 0
d.append("definition{name: symmetryRuns, parameters: [], result: Bool, body: (StructureRules::symmetryTestRuns (configurationVerdict))}")
t.append("theorem{\n  name: whether_the_symmetry_test_runs,\n  parameters: [],\n  statement: (((if (symmetryRuns) then 1 else 0) =? %d) = true),\n  proof: decide{},\n  axioms: []\n}" % int(runs_sym))
print("symmetry test runs:", runs_sym)
head = [BS + "begin{lexlean}{StructureResults}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}", BS + "useglossary{prism.arch@1.0.0}",
        BS + "importmodule{CodeRules}", BS + "importmodule{StructureRules}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + BS + "end{semanticmodule}\n" + BS + "end{lexlean}\n")
print("wrote", out)
