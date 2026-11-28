"""Generate app/src/Atlas.lex.tex and simulate every theorem in Python first.

Coordinates are offset Nat: 0, 1, 2 stand for -1, 0, +1.
"""
import itertools, sys

out_path = sys.argv[1]
BS = chr(92)

# ---- the objects ---------------------------------------------------------
roots = []
for p, q in itertools.combinations(range(4), 2):
    for sp in (1, -1):
        for sq in (1, -1):
            v = [0, 0, 0, 0]
            v[p], v[q] = sp, sq
            roots.append(tuple(v))
assert len(roots) == 24 and len(set(roots)) == 24
perms = list(itertools.permutations(range(4)))


def act(p, s, v):
    w = [v[perms[p][k]] for k in range(4)]
    return tuple(-w[k] if (s >> k) & 1 else w[k] for k in range(4))


P0, S0 = 9, 6  # the fixed Atlas-derived map of T4
modelA = [act(P0, S0, roots[x]) for x in range(8)]
modelB = list(modelA)
modelB[3] = roots[20]  # one hidden state replaced by another root
null = [(1, 0, 0, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, -1, 0, 0),
        (0, 0, 1, 0), (0, 0, -1, 0), (0, 0, 0, 1), (0, 0, 0, -1)]


def addr(x):
    return (5 * x + 3) % 8


modelH = [modelA[addr(x)] for x in range(8)]  # same states, content-addressed order


def is_proj(space, model):
    return any(all(act(p, s, space[x]) == model[x] for x in range(8))
               for p in range(24) for s in range(16))


sim = {
    "atlas->A": is_proj(roots, modelA),
    "atlas->B": is_proj(roots, modelB),
    "null->A": is_proj(null, modelA),
    "atlas->H": is_proj(roots, modelH),
    "addressed atlas->H": is_proj([roots[addr(x)] for x in range(8)], modelH),
    "stab": sum(all(act(p, s, r) in roots for r in roots) for p in range(24) for s in range(16)),
    "addr injective": len({addr(x) for x in range(8)}) == 8,
    "H is a rearrangement of A": sorted(modelH) == sorted(modelA),
}
print(sim)
assert sim == {"atlas->A": True, "atlas->B": False, "null->A": False, "atlas->H": False, "addressed atlas->H": True,
               "stab": 384, "addr injective": True, "H is a rearrangement of A": True}

# ---- emit ----------------------------------------------------------------
def mk(v):
    return "(mk %d %d %d %d)" % tuple(c + 1 for c in v)


def chain(var, items, default):
    s = default
    for i in reversed(range(len(items))):
        s = f"(if ({var} =? {i}) then {items[i]} else {s})"
    return s


def table(name, vecs):
    return ("definition{name: %s, parameters: [x : Nat], result: V4, body: %s}"
            % (name, chain("x", [mk(v) for v in vecs], "(mk 1 1 1 1)")))


def forall(name, params, call_params, test):
    """Bool: test holds for every index below fuel."""
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: Bool,\n"
            "  body: (match fuel | Nat.zero => true | Nat.succ rest => (%s && (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, test, name, call_params))


def exists(name, params, call_params, test):
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: Bool,\n"
            "  body: (match fuel | Nat.zero => false | Nat.succ rest => (%s || (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, test, name, call_params))


def count(name, params, call_params, term):
    return ("definition{\n  name: %s,\n  parameters: [%sfuel : Nat],\n  result: Nat,\n"
            "  body: (match fuel | Nat.zero => 0 | Nat.succ rest => (%s + (%s %srest))),\n"
            "  recursive_argument: fuel\n}" % (name, params, term, name, call_params))


def thm(name, statement):
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: %s,\n  proof: decide{},\n  axioms: []\n}"
            % (name, statement))


coord = ["(project v a)", "(project v b)", "(project v c)", "(project v d)"]
perm_items = ["(mk %s %s %s %s)" % tuple(coord[perms[p][k]] for k in range(4)) for p in range(24)]

D = []
D.append("structure{name: V4, type_parameters: [], parameters: [], fields: [{name: a, type: Nat}, {name: b, type: Nat}, {name: c, type: Nat}, {name: d, type: Nat}]}")
D.append("definition{name: mk, parameters: [a : Nat, b : Nat, c : Nat, d : Nat], result: V4, body: (record V4 {a := a, b := b, c := c, d := d})}")
D.append("definition{name: eqV, parameters: [u : V4, v : V4], result: Bool, body: ((((project u a) =? (project v a)) && ((project u b) =? (project v b))) && (((project u c) =? (project v c)) && ((project u d) =? (project v d))))}")
# T1: the Atlas block
D.append(table("root", roots))
D.append("definition{name: nonzero, parameters: [x : Nat], result: Nat, body: (if (x =? 1) then 0 else 1)}")
D.append("definition{name: isRoot, parameters: [v : V4], result: Bool, body: ((((nonzero (project v a)) + (nonzero (project v b))) + ((nonzero (project v c)) + (nonzero (project v d)))) =? 2)}")
D.append("definition{name: permute, parameters: [p : Nat, v : V4], result: V4, body: %s}" % chain("p", perm_items, "v"))
D.append("definition{name: flip, parameters: [bit : Nat, x : Nat], result: Nat, body: (if (bit =? 1) then (prim subtract 2 x : Nat) else x)}")
D.append("definition{name: bitOf, parameters: [s : Nat, k : Nat], result: Nat, body: (prim remainder (prim quotient s k 0 : Nat) 2 0 : Nat)}")
D.append("definition{name: signs, parameters: [s : Nat, v : V4], result: V4, body: (mk (flip (bitOf s 1) (project v a)) (flip (bitOf s 2) (project v b)) (flip (bitOf s 4) (project v c)) (flip (bitOf s 8) (project v d)))}")
D.append("definition{name: act, parameters: [p : Nat, s : Nat, v : V4], result: V4, body: (signs s (permute p v))}")
D.append(forall("rootsAreRoots", "", "", "(isRoot (root rest))"))
D.append(forall("differsBelow", "i : Nat, ", "i ", "((i =? rest) || (not (eqV (root i) (root rest))))"))
D.append(forall("rootsDistinct", "", "", "(differsBelow rest 24)"))
D.append(forall("keepsRoots", "p : Nat, s : Nat, ", "p s ", "(isRoot (act p s (root rest)))"))
D.append(count("countSigns", "p : Nat, ", "p ", "(if (keepsRoots p rest 24) then 1 else 0)"))
D.append(count("countSymmetries", "", "", "(countSigns rest 16)"))
# the models and the null space
D.append(table("modelA", modelA))
D.append(table("modelB", modelB))
D.append("definition{name: address, parameters: [x : Nat], result: Nat, body: (prim remainder ((prim multiply 5 x : Nat) + 3) 8 0 : Nat)}")
D.append("definition{name: modelH, parameters: [x : Nat], result: V4, body: (modelA (address x))}")
D.append(table("nullSpace", null))
D.append("definition{name: spaceAtlas, parameters: [], result: Nat, body: 0}")
D.append("definition{name: spaceNull, parameters: [], result: Nat, body: 1}")
D.append("definition{name: spaceAddressed, parameters: [], result: Nat, body: 2}")
D.append("definition{name: space, parameters: [sp : Nat, x : Nat], result: V4, body: (if (sp =? 0) then (root x) else (if (sp =? 1) then (nullSpace x) else (root (address x))))}")
D.append("definition{name: model, parameters: [m : Nat, x : Nat], result: V4, body: (if (m =? 0) then (modelA x) else (if (m =? 1) then (modelB x) else (modelH x)))}")
# T2: Projection
D.append(forall("reproduces", "sp : Nat, m : Nat, p : Nat, s : Nat, ", "sp m p s ", "(eqV (act p s (space sp rest)) (model m rest))"))
D.append(exists("someSign", "sp : Nat, m : Nat, p : Nat, ", "sp m p ", "(reproduces sp m p rest 8)"))
D.append(exists("someMap", "sp : Nat, m : Nat, ", "sp m ", "(someSign sp m rest 16)"))
D.append("definition{name: isProjection, parameters: [sp : Nat, m : Nat], result: Bool, body: (someMap sp m 24)}")
# T3 helpers
D.append(forall("addressDiffersBelow", "i : Nat, ", "i ", "((i =? rest) || (not ((address i) =? (address rest))))"))
D.append(forall("addressInjective", "", "", "(addressDiffersBelow rest 8)"))
D.append(exists("occursInA", "v : V4, ", "v ", "(eqV v (modelA rest))"))
D.append(forall("sameStates", "", "", "(occursInA (modelH rest) 8)"))
# T4: outputs
D.append("definition{name: readout, parameters: [v : V4], result: Nat, body: (((prim multiply 3 (project v a) : Nat) + (prim multiply 5 (project v b) : Nat)) + ((prim multiply 7 (project v c) : Nat) + (prim multiply 11 (project v d) : Nat)))}")
D.append(forall("outputsReproduced", "", "", "((readout (act %d %d (root rest))) =? (readout (modelA rest)))" % (P0, S0)))

T = []
T.append(thm("t1_block_has_24_roots", "((rootsAreRoots 24) = true)"))
T.append(thm("t1_roots_are_distinct", "((rootsDistinct 24) = true)"))
T.append(thm("t1_all_384_signed_permutations_keep_the_roots", "((countSymmetries 24) = 384)"))
T.append(thm("t1_parameter_chain", "(((prim multiply 8 3 : Nat) = 24) && (((prim multiply 4 24 : Nat) = 96) && (((prim multiply 96 128 : Nat) = 12288) && ((prim multiply 48 256 : Nat) = 12288))))".replace(" = ", " =? ").join(["(", " = true)"])))
T.append(thm("t1_group_order_arithmetic", "((((prim multiply 75600 4608 : Nat) =? 348364800) && ((prim multiply 348364800 2 : Nat) =? 696729600)) = true)"))
T.append(thm("t2_atlas_space_projects_onto_model_a", "((isProjection (spaceAtlas) 0) = true)"))
T.append(thm("t2_null_space_does_not_project_onto_model_a", "((isProjection (spaceNull) 0) = false)"))
T.append(thm("t3_address_is_injective", "((addressInjective 8) = true)"))
T.append(thm("t3_addressed_model_has_the_same_states", "((sameStates 8) = true)"))
T.append(thm("t3_addressed_model_is_not_a_projection", "((isProjection (spaceAtlas) 2) = false)"))
T.append(thm("t3_addressing_space_and_model_alike_keeps_the_projection", "((isProjection (spaceAddressed) 2) = true)"))
T.append(thm("t4_fixed_map_reproduces_every_output", "((outputsReproduced 8) = true)"))
T.append(thm("t4_no_map_reaches_model_b", "((isProjection (spaceAtlas) 1) = false)"))

head = [BS + "begin{lexlean}{Atlas}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(D + T) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(D), "definitions", len(T), "theorems")
