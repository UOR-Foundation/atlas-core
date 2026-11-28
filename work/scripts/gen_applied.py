"""Generate app/src/Applied.lex.tex: the formal answers to Q1, Q2 (the part the kernel can reach),
Q3 and the coding map of Q4. Integers only; every theorem is simulated here first.

Q1  A decoy exists: 96 vectors with the Atlas's census and tight frame that is not the Atlas.
    Proof of difference: in the Atlas every cell is equivalent (proved earlier), so a count made
    at a cell is the same at every cell; in the decoy the same count takes two different values.
Q2  The 11 kinds of pairs are (inner product, pattern of shared blocks). Proved: seen from cell 0
    they have sizes 1, 12, 8, 24, 16, 6, 6, 2, 12, 8, 1.
Q3  A toy layer whose weight depends only on the kind of the pair commutes with all four generators
    (which also shows the generators preserve the kinds, since the weights are distinct).
    A toy layer that also looks at the level does not commute (explicit witness).
Q4  Nearest-cell coding in integer arithmetic sends every cell to itself.
Usage: gen_applied.py <atlas-core.json> <census.json> <census_facts.json> <exact.json> <out .lex.tex>
"""
import sys, json

core, cj, fj, ej, out_path = sys.argv[1:6]
BS = chr(92)
cells = json.load(open(core))["object"]["cells"]
C, F, E = json.load(open(cj)), json.load(open(fj)), json.load(open(ej))
N = 96
V = [list(map(int, c["coordinate"]["root_doubled"])) for c in cells]
W = [list(map(int, w)) for w in E["decoy_vectors"]]
dot = lambda u, v: sum(a * b for a, b in zip(u, v))
gens = [F["generators"][k] for k in ("sigma", "tau", "flip0", "flip1")]
systems = {b["block_size"]: b["labels"] for b in C["block_systems"]}
SIZES = [2, 4, 8, 16, 24, 48]
IPC = {8: 0, 4: 1, 0: 2, -4: 3, -8: 4}


def code(a, b):
    k = IPC[dot(V[a], V[b])]
    for s in SIZES:
        k = k * 2 + (1 if systems[s][a] == systems[s][b] else 0)
    return k


codes0 = {}
for b in range(N):
    codes0[code(0, b)] = codes0.get(code(0, b), 0) + 1
assert len(codes0) == 11 and len({code(a, b) for a in range(N) for b in range(N)}) == 11
order_codes = sorted(codes0)
weight = {k: w for k, w in zip(order_codes, (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31))}
assert all(code(g[a], g[b]) == code(a, b) for g in gens for a in range(N) for b in range(N))
modality = [(c // 8) % 3 for c in range(N)]
bad = lambda c, a: weight[code(a, c)] + modality[c]
wit = next((k, c, a) for k, g in enumerate(gens) for c in range(N) for a in range(N) if bad(g[c], g[a]) != bad(c, a))


def local(X, x):
    nb = [b for b in range(N) if dot(X[x], X[b]) == 4]
    return sum(1 for b in nb for c in nb if dot(X[b], X[c]) == 4)


w1, w2 = E["decoy_witness_cells"]
la0, la50, ld1, ld2 = local(V, 0), local(V, 50), local(W, w1), local(W, w2)
assert la0 == la50 and ld1 != ld2
cen = lambda X: {tuple(sorted((g, sum(1 for b in X if dot(a, b) == g)) for g in (8, 4, 0, -4, -8))) for a in X}
assert cen(V) == cen(W) == {((-8, 1), (-4, 20), (0, 54), (4, 20), (8, 1))}
assert all(W[i + 48] == [-x for x in W[i]] for i in range(48))
is_root = lambda v: dot(v, v) == 8 and len({x % 2 for x in v}) == 1 and sum(v) % 4 == 0
assert all(is_root(w) for w in W)
Fm = [[sum(w[i] * w[j] for w in W) for j in range(8)] for i in range(8)]
assert all(Fm[i][j] == (96 if i == j else 0) for i in range(8) for j in range(8))
best = lambda x: max(range(N), key=lambda c: (dot(x, V[c]), -c))
assert all(best(V[c]) == c for c in range(N))
print("simulation passed: decoy census and frame; local counts Atlas %d, %d; decoy %d, %d; 11 kinds %s; witness %s"
      % (la0, la50, ld1, ld2, [codes0[k] for k in order_codes], wit))


def tree(var, items, lo=0, hi=None):
    hi = len(items) if hi is None else hi
    if hi - lo == 1:
        return str(items[lo])
    mid = (lo + hi) // 2
    return f"(if ({var} <? {mid}) then {tree(var, items, lo, mid)} else {tree(var, items, mid, hi)})"


def loop(kind, name, params, call, term):
    base, op, res = {"all": ("true", "&&", "Bool"), "count": ("0", "+", "Nat")}[kind]
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: %s,\n"
            "  body: (match fuel | Nat.zero => %s | Nat.succ rest => (%s %s (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, res, base, term, op, name, call))


def thm(name, statement):
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: %s,\n  proof: decide{},\n  axioms: []\n}" % (name, statement))


def conj(terms):
    e = terms[0]
    for t in terms[1:]:
        e = f"({e} && {t})"
    return e


IMG = "Equivariant::image"
SH = "Census::shifted"
d, t = [], []
# ---- Q1 the decoy
d.append("definition{name: decoy, parameters: [c : Nat], result: E8::V8, body: %s}"
         % tree("c", ["(E8::mk %s)" % " ".join(str(x + 2) for x in w) for w in W]))
d.append(loop("all", "decoyRoots", "", "", "(E8::isRoot (decoy rest))"))
d.append(loop("all", "decoyPairs", "", "", "(E8::opposite (decoy rest) (decoy (rest + 48)))"))
for nm, off in (("Same", 24), ("Plus", 28), ("Zero", 32), ("Minus", 36), ("Opposite", 40)):
    d.append(loop("count", "decoy" + nm, "c : Nat, ", "c ", "(if (%s (decoy c) (decoy rest) %d) then 1 else 0)" % (SH, off)))
d.append(loop("all", "decoyCensus", "", "", conj(["((decoySame rest 96) =? 1)", "((decoyPlus rest 96) =? 20)", "((decoyZero rest 96) =? 54)",
                                                    "((decoyMinus rest 96) =? 20)", "((decoyOpposite rest 96) =? 1)"])))
fields = "abcdefgh"
for f in fields:
    d.append(loop("count", "dsum_" + f, "", "", "(project (decoy rest) %s)" % f))
terms = []
for i, f in enumerate(fields):
    for g2 in fields[i:]:
        d.append(loop("count", "dsum_%s%s" % (f, g2), "", "", "(prim multiply (project (decoy rest) %s) (project (decoy rest) %s) : Nat)" % (f, g2)))
        terms.append("(((dsum_%s%s 96) + 384) =? ((prim multiply 2 ((dsum_%s 96) + (dsum_%s 96)) : Nat) + %d))" % (f, g2, f, g2, 96 if f == g2 else 0))
d.append("definition{name: decoyFrame, parameters: [], result: Bool, body: %s}" % conj(terms))
for nm, fn in (("Decoy", "decoy"), ("Atlas", IMG)):
    d.append(loop("count", "third" + nm, "x : Nat, b : Nat, ", "x b ", "(if ((%s (%s x) (%s rest) 28) && (%s (%s b) (%s rest) 28)) then 1 else 0)" % (SH, fn, fn, SH, fn, fn)))
    d.append(loop("count", "local" + nm, "x : Nat, ", "x ", "(if (%s (%s x) (%s rest) 28) then (third%s x rest 96) else 0)" % (SH, fn, fn, nm)))
t.append(thm("the_decoy_has_the_census_and_frame_of_the_atlas", "(((((decoyRoots 96) && (decoyPairs 48)) && (decoyCensus 96)) && (decoyFrame)) = true)"))
t.append(thm("the_decoy_is_not_the_atlas_its_cells_are_not_all_alike",
             "(((((localAtlas 0 96) =? %d) && ((localAtlas 50 96) =? %d)) && (((localDecoy %d 96) =? %d) && ((localDecoy %d 96) =? %d))) = true)"
             % (la0, la50, w1, ld1, w2, ld2)))
# ---- Q2 the kinds
d.append("definition{name: productClass, parameters: [a : Nat, b : Nat], result: Nat, body: (if (%s (%s a) (%s b) 24) then 0 else (if (%s (%s a) (%s b) 28) then 1 else (if (%s (%s a) (%s b) 32) then 2 else (if (%s (%s a) (%s b) 36) then 3 else 4))))}"
         % ((SH, IMG, IMG) * 4))
blk = {2: "Census::blocks48of2", 4: "Census::blocks24of4", 8: "Census::blocks12of8", 16: "Census::blocks6of16", 24: "Census::blocks4of24", 48: "Census::blocks2of48"}
e = "(productClass a b)"
for s in SIZES:
    e = "((prim multiply 2 %s : Nat) + (if ((%s a) =? (%s b)) then 1 else 0))" % (e, blk[s], blk[s])
d.append("definition{name: kind, parameters: [a : Nat, b : Nat], result: Nat, body: %s}" % e)
d.append(loop("count", "kindCount", "k : Nat, ", "k ", "(if ((kind 0 rest) =? k) then 1 else 0)"))
t.append(thm("seen_from_one_cell_there_are_eleven_kinds_of_pairs",
             "(%s = true)" % conj(["((kindCount %d 96) =? %d)" % (k, codes0[k]) for k in order_codes])))
# ---- Q3 the toy layers
w = "1"
for k in reversed(order_codes):
    w = "(if (k =? %d) then %d else %s)" % (k, weight[k], w)
d.append("definition{name: weight, parameters: [k : Nat], result: Nat, body: %s}" % w)
d.append("definition{name: response, parameters: [c : Nat, a : Nat], result: Nat, body: (weight (kind a c))}")
d.append("definition{name: responseWithLevel, parameters: [c : Nat, a : Nat], result: Nat, body: ((weight (kind a c)) + (Classes::modality c))}")
d.append(loop("all", "commutesBelow", "g : Nat, c : Nat, ", "g c ", "((response (Census::applyGen g c) (Census::applyGen g rest)) =? (response c rest))"))
d.append(loop("all", "commutesFor", "g : Nat, ", "g ", "(commutesBelow g rest 96)"))
for gi, gname in enumerate(("the_scope_rotation", "the_context_rotation", "the_first_involution", "the_second_involution")):
    t.append(thm("a_layer_weighted_by_kind_commutes_with_" + gname, "((commutesFor %d 96) = true)" % gi))
k, c, a = wit
t.append(thm("a_layer_that_reads_the_level_does_not_commute",
             "((not ((responseWithLevel (Census::applyGen %d %d) (Census::applyGen %d %d)) =? (responseWithLevel %d %d))) = true)" % (k, c, k, a, c, a)))
# ---- Q4 the coding map
d.append("definition{name: closer, parameters: [x : E8::V8, c : Nat, b : Nat], result: Bool, body: (((E8::product x (%s b)) + (prim multiply 2 (E8::total (%s c)) : Nat)) <? ((E8::product x (%s c)) + (prim multiply 2 (E8::total (%s b)) : Nat)))}" % (IMG, IMG, IMG, IMG))
d.append("definition{\n  name: nearest,\n  parameters: [x : E8::V8, fuel : Nat],\n  result: Nat,\n"
         "  body: (match fuel | Nat.zero => 0 | Nat.succ rest => (let b : Nat := (nearest x rest); (if (closer x rest b) then rest else b))),\n"
         "  recursive_argument: fuel\n}")
d.append(loop("all", "codesToItself", "", "", "((nearest (%s rest) 96) =? rest)" % IMG))
t.append(thm("nearest_cell_coding_sends_every_cell_to_itself", "((codesToItself 96) = true)"))
head = [BS + "begin{lexlean}{Applied}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{Census}", BS + "importmodule{Classes}", BS + "importmodule{E8}",
        BS + "importmodule{Equivariant}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(d), "definitions", len(t), "theorems")
