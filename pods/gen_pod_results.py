"""Turn the pod test's counts into a LexLean module so that Lean's kernel applies the sealed rules. Integers only.
Usage: gen_pod_results.py <out PodResults.lex.tex> <atlas.json> <decoy.json> <rep atlas.json> <rep decoy.json>"""
import json, sys
BS = chr(92)
out, a1, d1, a2, d2 = sys.argv[1:6]
L = lambda p: json.load(open(p, encoding="utf-8"))["groups"]
A1, D1, A2, D2 = L(a1), L(d1), L(a2), L(d2)
ahead = lambda A, D, k: sum(d[k] >= a[k] for a in A for d in D)
passing = lambda G: sum(2 * g["accuracy_hits"] >= g["accuracy_trials"] for g in G)
own = sum(g["fidelity_own"] > g["fidelity_other"] for g in A1 + D1)
f1, r1, r2, f2 = ahead(A1, D1, "fidelity_own"), ahead(A1, D1, "R"), ahead(A2, D2, "R"), ahead(A2, D2, "fidelity_own")
n = len(A1) * len(D1)
print("first run: gate %d and %d of 6; own table closer in %d of 12; decoy ahead on fidelity %d of %d, on transfer %d of %d" % (passing(A1), passing(D1), own, f1, n, r1, n))
print("replication: gate %d and %d of 6; decoy ahead on transfer %d of %d (fidelity %d of %d, description)" % (passing(A2), passing(D2), r2, n, f2, n))
d = ["definition{name: gateFirst, parameters: [], result: Bool, body: ((5 <=? %d) && (5 <=? %d))}" % (passing(A1), passing(D1)),
     "definition{name: gateSecond, parameters: [], result: Bool, body: ((5 <=? %d) && (5 <=? %d))}" % (passing(A2), passing(D2)),
     "definition{name: firstSupports, parameters: [], result: Bool, body: (StructureRules::modelSupports %d %d %d %d)}" % (f1, n, r1, n),
     "definition{name: firstOrdinary, parameters: [], result: Bool, body: (StructureRules::modelOrdinary %d %d %d %d)}" % (f1, n, r1, n),
     "definition{name: secondSupports, parameters: [], result: Bool, body: (StructureRules::above %d %d)}" % (r2, n),
     "definition{name: secondOrdinary, parameters: [], result: Bool, body: (StructureRules::ordinary %d %d)}" % (r2, n),
     "definition{name: outcome, parameters: [gate : Bool, supports : Bool, plain : Bool], result: Nat, body: (if gate then (if supports then 0 else (if plain then 1 else 4)) else 3)}"]
v = lambda g, s, o: 3 if not g else (0 if s else (1 if o else 4))
v1 = v(passing(A1) >= 5 and passing(D1) >= 5, 100 * f1 < n and 100 * r1 < n, n <= 10 * f1 or n <= 10 * r1)
v2 = v(passing(A2) >= 5 and passing(D2) >= 5, 100 * r2 < n, n <= 10 * r2)
names = {0: "supported", 1: "refuted", 3: "not interpreted", 4: "inconclusive"}
print("verdicts: first run %s, replication %s" % (names[v1], names[v2]))
t = ["theorem{\n  name: the_verdict_of_the_first_pod_run,\n  parameters: [],\n  statement: (((outcome (gateFirst) (firstSupports) (firstOrdinary)) =? %d) = true),\n  proof: decide{},\n  axioms: []\n}" % v1,
     "theorem{\n  name: the_verdict_of_the_pod_replication,\n  parameters: [],\n  statement: (((outcome (gateSecond) (secondSupports) (secondOrdinary)) =? %d) = true),\n  proof: decide{},\n  axioms: []\n}" % v2]
head = [BS + "begin{lexlean}{PodResults}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}", BS + "useglossary{prism.arch@1.0.0}",
        BS + "importmodule{StructureRules}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + BS + "end{semanticmodule}\n" + BS + "end{lexlean}\n")
