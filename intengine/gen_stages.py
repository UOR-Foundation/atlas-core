"""Generate app/src/Stages.lex.tex: the engine's integer stages as LexLean definitions, the canonical
reference, plus theorems that pin the Python engine to them.

Each theorem states the values the Python scalar reference (stages.py) returns on a list of inputs.
Lean's kernel recomputes them from the LexLean definitions. Any difference between the two
definitions on those inputs makes the check fail. Integers only.
Usage: gen_stages.py <out Stages.lex.tex>
"""
import sys, random
import stages as S

out_path = sys.argv[1]
BS = chr(92)
ONE = S.ONE
d = []
d.append("definition{\n  name: twoTo,\n  parameters: [k : Nat],\n  result: Nat,\n  body: (match k | Nat.zero => 1 | Nat.succ rest => (prim multiply 2 (twoTo rest) : Nat)),\n  recursive_argument: k\n}")
d.append("definition{name: roundShift, parameters: [x : Nat, k : Nat], result: Nat, body: (if (k =? 0) then x else (let p : Nat := (twoTo k); (let q : Nat := (prim quotient x p 0 : Nat); (let r : Nat := (prim remainder x p 0 : Nat); (let h : Nat := (prim quotient p 2 0 : Nat); (if (h <? r) then (q + 1) else (if ((r =? h) && ((prim remainder q 2 0 : Nat) =? 1)) then (q + 1) else q)))))))}")
d.append("definition{name: divRound, parameters: [n : Nat, m : Nat], result: Nat, body: (let q : Nat := (prim quotient n m 0 : Nat); (let r : Nat := (prim remainder n m 0 : Nat); (if (m <? (prim multiply 2 r : Nat)) then (q + 1) else (if (((prim multiply 2 r : Nat) =? m) && ((prim remainder q 2 0 : Nat) =? 1)) then (q + 1) else q))))}")
d.append("definition{\n  name: rootFrom,\n  parameters: [n : Nat, r : Nat, fuel : Nat],\n  result: Nat,\n  body: (match fuel | Nat.zero => r | Nat.succ rest => (let c : Nat := (r + (twoTo rest)); (if ((prim multiply c c : Nat) <=? n) then (rootFrom n c rest) else (rootFrom n r rest)))),\n  recursive_argument: fuel\n}")
d.append("definition{name: intRoot, parameters: [n : Nat], result: Nat, body: (rootFrom n 0 40)}")
d.append("definition{name: one, parameters: [], result: Nat, body: %d}" % ONE)
d.append("definition{\n  name: horner,\n  parameters: [r : Nat, j : Nat, fuel : Nat],\n  result: Nat,\n  body: (match fuel | Nat.zero => (one) | Nat.succ rest => (prim subtract (one) (divRound (prim multiply r (horner r (j + 1) rest) : Nat) (prim multiply j 65536 : Nat)) : Nat)),\n  recursive_argument: fuel\n}")
d.append("definition{name: expNeg, parameters: [t : Nat], result: Nat, body: (roundShift (horner (prim remainder t %d 0 : Nat) 1 %d) (prim quotient t %d 0 : Nat))}" % (S.LN2_E, S.HORNER_TERMS, S.LN2_E))
d.append("definition{name: tanhPos, parameters: [u : Nat], result: Nat, body: (let e : Nat := (expNeg (prim multiply 32 u : Nat)); (divRound (prim multiply (prim subtract (one) e : Nat) (one) : Nat) ((one) + e)))}")
d.append("definition{name: geluInner, parameters: [x : Nat], result: Nat, body: (roundShift (prim multiply (x + (roundShift (prim multiply (prim multiply (prim multiply x x : Nat) x : Nat) %d : Nat) %d)) %d : Nat) %d)}"
         % (S.GELU_CUBE, 2 * S.A_BITS + S.W_BITS, S.GELU_SCALE, S.W_BITS))
d.append("definition{name: geluPos, parameters: [x : Nat], result: Nat, body: (if (%d <=? x) then x else (roundShift (prim multiply x ((one) + (tanhPos (geluInner x))) : Nat) %d))}" % (S.GELU_LIMIT, S.ONE_BITS + 1))
d.append("definition{name: geluNeg, parameters: [x : Nat], result: Nat, body: (if (%d <=? x) then 0 else (roundShift (prim multiply x (prim subtract (one) (tanhPos (geluInner x)) : Nat) : Nat) %d))}" % (S.GELU_LIMIT, S.ONE_BITS + 1))


def thm(name, pairs, fmt):
    e = None
    for args, val in pairs:
        term = "(%s =? %d)" % (fmt % args, val)
        e = term if e is None else "(%s && %s)" % (e, term)
    return ("theorem{\n  name: %s,\n  parameters: [],\n  statement: (%s = true),\n  proof: decide{},\n  axioms: []\n}" % (name, e))


rng = random.Random(20261128)
t = []
xs = [0, 1, 2, 3, 5, 7, 4095, 4096, 4097, 123456789, (1 << 40) + 12345] + [rng.randrange(1 << 50) for _ in range(6)]
t.append(thm("the_engine_rounds_shifts_as_defined",
             [((x, k), S.round_shift(x, k)) for x in xs for k in (0, 1, 3, 11, 20, 31)][:60], "(roundShift %d %d)"))
t.append(thm("the_engine_rounds_divisions_as_defined",
             [((n, m), S.div_round(n, m)) for n in xs for m in (1, 2, 3, 768, 65536, 786432, ONE + 12345)][:60], "(divRound %d %d)"))
ns = [0, 1, 2, 3, 4, 15, 16, 17, 1 << 40, (1 << 40) - 1, 10 ** 15] + [rng.randrange(1 << 70) for _ in range(8)]
t.append(thm("the_engine_takes_integer_roots_as_defined", [((n,), S.int_root(n, 40)) for n in ns], "(intRoot %d)"))
ts = [0, 1, 2, 100, S.LN2_E - 1, S.LN2_E, S.LN2_E + 1, 65536, 3 * 65536, 20 * 65536, 62 * S.LN2_E, 70 * S.LN2_E] + [rng.randrange(40 * 65536) for _ in range(10)]
t.append(thm("the_engine_computes_the_exponential_as_defined", [((x,), S.exp_neg(x)) for x in ts], "(expNeg %d)"))
us = [0, 1, 100, 2048, 4096, 8192, 40000] + [rng.randrange(12 << 12) for _ in range(8)]
t.append(thm("the_engine_computes_the_hyperbolic_tangent_as_defined", [((u,), S.tanh_pos(u)) for u in us], "(tanhPos %d)"))
gs = [0, 1, 100, 2048, 4096, 8192, S.GELU_LIMIT - 1, S.GELU_LIMIT, S.GELU_LIMIT + 1, 50000] + [rng.randrange(9 << 12) for _ in range(8)]
t.append(thm("the_engine_computes_the_activation_as_defined_above_zero", [((x,), S.gelu_pos(x)) for x in gs], "(geluPos %d)"))
t.append(thm("the_engine_computes_the_activation_as_defined_below_zero", [((x,), S.gelu_neg(x)) for x in gs], "(geluNeg %d)"))
head = [BS + "begin{lexlean}{Stages}", BS + "useglossary{lexlean.std.bool@1.2.0}", BS + "useglossary{lexlean.std.nat@1.2.0}",
        BS + "useglossary{prism.arch@1.0.0}", BS + "title{Text application model}", BS + "begin{semanticmodule}"]
tail = [BS + "end{semanticmodule}", BS + "end{lexlean}"]
open(out_path, "w", encoding="utf-8", newline="\n").write("\n".join(head) + "\n" + "\n\n".join(d + t) + "\n" + "\n".join(tail) + "\n")
print("wrote", out_path, len(d), "definitions", len(t), "theorems")
