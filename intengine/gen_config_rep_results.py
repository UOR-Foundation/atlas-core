"""Turn the configuration replication's counts into a LexLean module, so that Lean's kernel applies the sealed rules.
The first three files are the new models (they decide the verdict); the rest are description. Integers only.
Usage: gen_config_rep_results.py <out> <new model json> x3 <described model json> ..."""
import sys, json
out, files = sys.argv[1], sys.argv[2:]
BS = chr(92)
runs = [json.load(open(f, encoding="utf-8")) for f in files]
d, sup, ordi = [], 0, 0
for i, r in enumerate(runs):
    c = [r[k]["ahead"] for k in ("one", "two", "three")] + [r[k]["nulls"] for k in ("one", "two", "three")]
    a1, a2, a3, n1, n2, n3 = c
    s = 100 * a1 < n1 and 100 * a2 < n2 and 100 * a3 < n3
    o = n1 <= 10 * a1 or n2 <= 10 * a2 or n3 <= 10 * a3
    if i < 3:
        sup += s
        ordi += o
    d.append("definition{name: supports%d, parameters: [], result: Bool, body: ((StructureRules::modelSupports %d %d %d %d) && (StructureRules::above %d %d))}" % (i, a1, n1, a2, n2, a3, n3))
    d.append("definition{name: ordinary%d, parameters: [], result: Bool, body: ((StructureRules::modelOrdinary %d %d %d %d) || (StructureRules::ordinary %d %d))}" % (i, a1, n1, a2, n2, a3, n3))
    print("%s: random %d of %d, near copies %d of %d, symmetric %d of %d | supports %s ordinary %s%s" % (r["source"], a1, n1, a2, n2, a3, n3, s, o, "" if i < 3 else " (description)"))
tot = lambda p: "(((if (%s0) then 1 else 0) + (if (%s1) then 1 else 0)) + (if (%s2) then 1 else 0))" % (p, p, p)
d.append("definition{name: supporting, parameters: [], result: Nat, body: %s}" % tot("supports"))
d.append("definition{name: ordinaryCount, parameters: [], result: Nat, body: %s}" % tot("ordinary"))
d.append("definition{name: outcome, parameters: [], result: Nat, body: (CodeRules::verdict 3 (supporting) (ordinaryCount))}")
v = 0 if sup >= 2 else (1 if ordi >= 3 else 4)
desc = " && ".join("((if (ordinary%d) then 1 else 0) =? %d)" % (i, int((lambda r: r["one"]["nulls"] <= 10 * r["one"]["ahead"] or r["two"]["nulls"] <= 10 * r["two"]["ahead"] or r["three"]["nulls"] <= 10 * r["three"]["ahead"])(runs[i]))) for i in range(3, len(runs)))
t = ["theorem{\n  name: the_verdict_of_the_configuration_replication,\n  parameters: [],\n  statement: (((((supporting) =? %d) && ((ordinaryCount) =? %d)) && ((outcome) =? %d)) = true),\n  proof: decide{},\n  axioms: []\n}" % (sup, ordi, v)]
if len(runs) > 3:
    t.append("theorem{\n  name: the_earlier_models_against_the_symmetric_tables,\n  parameters: [],\n  statement: ((%s) = true),\n  proof: decide{},\n  axioms: []\n}" % desc)
print("supporting %d, ordinary %d of 3 -> verdict %d (%s)" % (sup, ordi, v, {0: "supported", 1: "refuted", 4: "inconclusive"}[v]))
head = [BS + "begin{lexlean}{ConfigReplication}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}", BS + "useglossary{prism.arch@1.0.0}",
        BS + "importmodule{CodeRules}", BS + "importmodule{StructureRules}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + BS + "end{semanticmodule}\n" + BS + "end{lexlean}\n")
