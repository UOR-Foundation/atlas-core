"""Generate app/src/Census.lex.tex: the facts the Atlas object forces, proved by Lean's kernel.

Cells are numbered by byte class (0..95), as in Equivariant.lex.tex, whose `image` gives the vector.
Every theorem is simulated here first. What is proved:
  - the inner-product census of every cell (1, 20, 54, 20, 1)
  - the vectors form a tight frame (sum of v v^T is 96 times the identity)
  - four generators (the two rotations and two involutions) are symmetries of the vector set
  - the symmetries are transitive: every cell is reached from cell 0
  - six systems of blocks are preserved by all four generators
  - the blocks of 24 are exactly the four scopes
  - the three levels, and the 256-edge graph, are NOT preserved (explicit witnesses)
  - second-moment identity holds, fourth-moment identity fails
Not proved here (named blocker): that the symmetry count is exactly 9,216, and that the six block
systems are all there are. Both need a search over all symmetries, beyond `decide` at this size.
Usage: gen_census.py <atlas-core.json> <explorer index.html> <group cache .npy> <census.json> <out .lex.tex> <out facts.json>
"""
import sys, json, collections
import numpy as np

core, html, cache, cj, out_path, facts_path = sys.argv[1:7]
BS = chr(92)
cells = json.load(open(core))["object"]["cells"]
C = json.load(open(cj))
N = 96
V = np.array([c["coordinate"]["root_doubled"] for c in cells], dtype=np.int64)
assert [c["coordinate"]["class"] for c in cells] == list(range(N))
vertex = [c["coordinate"]["vertex"] for c in cells]
G = V @ V.T
key = {tuple(v): i for i, v in enumerate(V.tolist())}
line = next(l for l in open(html, encoding="utf-8") if l.startswith("const D = "))
D, _ = json.JSONDecoder().raw_decode(line, len("const D = "))
reps = [tuple(D["reps"][c]) for b in D["blocks"] for c in b]
Xl = reps + [tuple(-x for x in r) for r in reps]
to_cell = np.array([key[x] for x in Xl])
Pm = to_cell[np.load(cache)[:, np.argsort(to_cell)]]
ident = np.arange(N)
sig = np.array([(c + 24) % 96 for c in range(N)])
tau = np.array([c - c % 8 + (c % 8 + 1) % 8 for c in range(N)])


def closure_size(gens):
    seen = {ident.tobytes()}
    fr = [ident]
    while fr:
        nf = []
        for x in fr:
            for g in gens:
                y = g[x]
                if y.tobytes() not in seen:
                    seen.add(y.tobytes())
                    nf.append(y)
        fr = nf
    return len(seen)


invs = [p for p in Pm if (p[p] == ident).all() and not (p == ident).all()]
gens = [sig, tau]
sizes = [closure_size(gens)]
while sizes[-1] < len(Pm):
    best = max(((closure_size(gens + [p]), i) for i, p in enumerate(invs[:200])), key=lambda t: t[0])
    gens.append(invs[best[1]])
    sizes.append(best[0])
print("generators: two rotations +", len(gens) - 2, "involutions; subgroup sizes", sizes)
extra = gens[2:]
allg = [("sigma", sig), ("tau", tau)] + [("flip%d" % i, g) for i, g in enumerate(extra)]

# ---- simulate
per = [collections.Counter(G[i].tolist()) for i in range(N)]
assert all(p == {8: 1, -8: 1, 4: 20, -4: 20, 0: 54} for p in per)
F = V.T @ V
assert (F == 96 * np.eye(8, dtype=np.int64)).all()
for _, g in allg:
    assert (G[np.ix_(g, g)] == G).all()
for g in extra:
    assert (g[g] == ident).all()
# reach certificate from cell 0
parent, via, depth = {0: 0}, {0: 0}, {0: 0}
fr = [0]
while fr:
    nf = []
    for x in fr:
        for k, (_, g) in enumerate(allg):
            y = int(g[x])
            if y not in depth:
                depth[y], parent[y], via[y] = depth[x] + 1, x, k
                nf.append(y)
    fr = nf
assert len(depth) == N
systems = [(b["blocks"], b["block_size"], b["labels"]) for b in C["block_systems"]]
assert sorted((a, b) for a, b, _ in systems) == [(2, 48), (4, 24), (6, 16), (12, 8), (24, 4), (48, 2)]
for nb, size, lab in systems:
    for _, g in allg:
        for c in range(N):
            r = lab.index(lab[c])
            assert lab[int(g[c])] == lab[int(g[r])]
lab24 = next(l for nb, s, l in systems if nb == 4)
scope = [c // 24 for c in range(N)]
assert all((scope[a] == scope[b]) == (lab24[a] == lab24[b]) for a in range(N) for b in range(N))
modality = [(c // 8) % 3 for c in range(N)]
wit_level = next((k, a, b) for k, (_, g) in enumerate(allg) for a in range(N) for b in range(N)
                 if modality[a] == modality[b] and modality[int(g[a])] != modality[int(g[b])])


def edge(i, j):
    di, dj, bi, bj = i % 3, j % 3, i // 3, j // 3
    if bi % 2 != bj % 2:
        return False
    hi, hj = bi // 2, bj // 2
    ham = sum(((hi >> k) & 1) != ((hj >> k) & 1) for k in range(4))
    return (di == dj and ham == 1) or (hi == hj and ((di == 1) != (dj == 1)))


wit_graph = next((k, a, b) for k, (_, g) in enumerate(allg) for a in range(N) for b in range(N)
                 if edge(vertex[a], vertex[b]) and not edge(vertex[int(g[a])], vertex[int(g[b])]))
print("witnesses: levels broken by generator %d on cells %d, %d; graph broken by generator %d on cells %d, %d" % (wit_level + wit_graph))
m2 = 96 * (2 * 64 + 40 * 16)
m4 = 96 * (2 * 4096 + 40 * 256)
assert 8 * m2 == 9216 * 64 and 80 * m4 != 3 * 9216 * 4096
print("simulation passed")
json.dump({"generators": {n: g.tolist() for n, g in allg}, "subgroup_sizes": sizes, "level_witness": wit_level, "graph_witness": wit_graph,
           "reach_depth_max": max(depth.values())}, open(facts_path, "w"), indent=1)


# ---- emit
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
d, t = [], []
for i, g in enumerate(extra):
    d.append("definition{name: flip%d, parameters: [c : Nat], result: Nat, body: %s}" % (i, tree("c", g.tolist())))
names = ["Classes::sigma", "Classes::tau"] + ["flip%d" % i for i in range(len(extra))]
d.append("definition{name: applyGen, parameters: [k : Nat, c : Nat], result: Nat, body: %s}"
         % "(if (k =? 0) then (Classes::sigma c) else (if (k =? 1) then (Classes::tau c) else %s))"
         % ("(flip0 c)" if len(extra) == 1 else "(if (k =? 2) then (flip0 c) else (flip1 c))"))
NG = len(names)
# the census
d.append("definition{name: shifted, parameters: [u : E8::V8, v : E8::V8, offset : Nat], result: Bool, body: (((E8::product u v) + offset) =? (prim multiply 2 ((E8::total u) + (E8::total v)) : Nat))}")
for nm, off in (("Same", 24), ("Plus", 28), ("Zero", 32), ("Minus", 36), ("Opposite", 40)):
    d.append(loop("count", "count" + nm, "c : Nat, ", "c ", "(if (shifted (%s c) (%s rest) %d) then 1 else 0)" % (IMG, IMG, off)))
d.append(loop("all", "censusHolds", "", "", conj(["((countSame rest 96) =? 1)", "((countPlus rest 96) =? 20)", "((countZero rest 96) =? 54)",
                                                    "((countMinus rest 96) =? 20)", "((countOpposite rest 96) =? 1)"])))
t.append(thm("every_cell_sees_1_20_54_20_1", "((censusHolds 96) = true)"))
# tight frame
fields = "abcdefgh"
for f in fields:
    d.append(loop("count", "sum_" + f, "", "", "(project (%s rest) %s)" % (IMG, f)))
frame_terms = []
for i, f in enumerate(fields):
    for g2 in fields[i:]:
        d.append(loop("count", "sum_%s%s" % (f, g2), "", "", "(prim multiply (project (%s rest) %s) (project (%s rest) %s) : Nat)" % (IMG, f, IMG, g2)))
        rhs = "((prim multiply 2 ((sum_%s 96) + (sum_%s 96)) : Nat) + %d)" % (f, g2, 96 if f == g2 else 0)
        frame_terms.append("(((sum_%s%s 96) + 384) =? %s)" % (f, g2, rhs))
d.append("definition{name: frameHolds, parameters: [], result: Bool, body: %s}" % conj(frame_terms))
t.append(thm("the_vectors_form_a_tight_frame", "((frameHolds) = true)"))
# symmetries
for i in range(len(extra)):
    d.append(loop("all", "flip%dProductBelow" % i, "a : Nat, ", "a ", "(Equivariant::sameProduct (%s a) (%s rest) (%s (flip%d a)) (%s (flip%d rest)))" % (IMG, IMG, IMG, i, IMG, i)))
    d.append(loop("all", "flip%dKeepsProducts" % i, "", "", "(flip%dProductBelow rest 96)" % i))
    d.append(loop("all", "flip%dIsInvolution" % i, "", "", "(((flip%d rest) <? 96) && ((flip%d (flip%d rest)) =? rest))" % (i, i, i)))
    t.append(thm("flip_%d_is_a_symmetry_of_the_vectors" % i, "(((flip%dIsInvolution 96) && (flip%dKeepsProducts 96)) = true)" % (i, i)))
# transitivity
order_cells = sorted(range(N), key=lambda c: depth[c])
d.append("definition{name: reachFrom, parameters: [c : Nat], result: Nat, body: %s}" % tree("c", [parent[c] for c in range(N)]))
d.append("definition{name: reachBy, parameters: [c : Nat], result: Nat, body: %s}" % tree("c", [via[c] for c in range(N)]))
d.append("definition{name: reachStep, parameters: [c : Nat], result: Nat, body: %s}" % tree("c", [depth[c] for c in range(N)]))
d.append(loop("all", "reached", "", "", "((rest =? 0) || (((applyGen (reachBy rest) (reachFrom rest)) =? rest) && ((reachStep (reachFrom rest)) <? (reachStep rest))))"))
t.append(thm("every_cell_is_reached_from_cell_zero", "((((reachStep 0) =? 0) && (reached 96)) = true)"))
# block systems
keep_terms = []
for nb, size, lab in systems:
    nm = "blocks%dof%d" % (nb, size)
    first = {}
    for c, l in enumerate(lab):
        first.setdefault(l, c)
    d.append("definition{name: %s, parameters: [c : Nat], result: Nat, body: %s}" % (nm, tree("c", lab)))
    d.append("definition{name: %sFirst, parameters: [l : Nat], result: Nat, body: %s}" % (nm, tree("l", [first[l] for l in range(nb)])))
    d.append(loop("count", nm + "Size", "l : Nat, ", "l ", "(if ((%s rest) =? l) then 1 else 0)" % nm))
    d.append(loop("all", nm + "Sizes", "", "", "((%sSize rest 96) =? %d)" % (nm, size)))
    d.append(loop("all", nm + "KeptBy", "k : Nat, ", "k ", "((%s (applyGen k rest)) =? (%s (applyGen k (%sFirst (%s rest)))))" % (nm, nm, nm, nm)))
    d.append(loop("all", nm + "Kept", "", "", "(%sKeptBy rest 96)" % nm))
    t.append(thm("the_%d_blocks_of_%d_are_preserved" % (nb, size), "(((%sSizes %d) && (%sKept %d)) = true)" % (nm, nb, nm, NG)))
d.append(loop("all", "scopeBelow", "a : Nat, ", "a ", "(if ((Classes::scope a) =? (Classes::scope rest)) then ((blocks4of24 a) =? (blocks4of24 rest)) else (not ((blocks4of24 a) =? (blocks4of24 rest))))"))
d.append(loop("all", "scopeIsBlock", "", "", "(scopeBelow rest 96)"))
t.append(thm("the_blocks_of_24_are_the_four_scopes", "((scopeIsBlock 96) = true)"))
k, a, b = wit_level
t.append(thm("the_three_levels_are_not_preserved",
             "((((Classes::modality %d) =? (Classes::modality %d)) && (not ((Classes::modality (applyGen %d %d)) =? (Classes::modality (applyGen %d %d))))) = true)" % (a, b, k, a, k, b)))
k, a, b = wit_graph
t.append(thm("the_256_edge_graph_is_not_preserved",
             "(((Bridge::atlasEdge (Equivariant::vertex %d) (Equivariant::vertex %d)) && (not (Bridge::atlasEdge (Equivariant::vertex (applyGen %d %d)) (Equivariant::vertex (applyGen %d %d))))) = true)" % (a, b, k, a, k, b)))
d.append("definition{name: secondMoment, parameters: [], result: Nat, body: (prim multiply 96 ((prim multiply 2 64 : Nat) + (prim multiply 40 16 : Nat)) : Nat)}")
d.append("definition{name: fourthMoment, parameters: [], result: Nat, body: (prim multiply 96 ((prim multiply 2 4096 : Nat) + (prim multiply 40 256 : Nat)) : Nat)}")
t.append(thm("the_second_moment_identity_holds_and_the_fourth_fails",
             "((((prim multiply 8 (secondMoment) : Nat) =? (prim multiply 9216 64 : Nat)) && (not ((prim multiply 80 (fourthMoment) : Nat) =? (prim multiply 3 (prim multiply 9216 4096 : Nat) : Nat)))) = true)"))
head = [BS + "begin{lexlean}{Census}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "importmodule{Bridge}", BS + "importmodule{Classes}", BS + "importmodule{E8}",
        BS + "importmodule{Equivariant}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(d), "definitions", len(t), "theorems:", [x.split("name: ")[1].split(",")[0] for x in t])
