"""Checks of the integer engine. Integers only in this file and in everything it imports from here.

1. Source audit: no float constant and no true division in the engine sources.
2. Stage self-test: array forms equal the scalar reference.
3. Determinism: two runs of the same prompt give the same content addresses.
4. Read and replace: the residual stream can be read after a block and written back unchanged
   without changing the result.
5. Receipts: content addresses of the weights, a hidden state and the scores.
Usage: run_checks.py <model folder> <out receipts.json>
"""
import ast, json, sys, time
import numpy as np
import stages as S
from intgpt2 import IntGPT2
from tokenizers import Tokenizer

folder, out = sys.argv[1:3]
here = __file__.replace("run_checks.py", "")
audit = {}
for name in ("stages.py", "intgpt2.py", "run_checks.py"):
    tree = ast.parse(open(here + name, encoding="utf-8").read())
    audit[name] = [(n.lineno, type(n).__name__) for n in ast.walk(tree)
                   if (isinstance(n, ast.Constant) and isinstance(n.value, float))
                   or (isinstance(n, (ast.BinOp, ast.AugAssign)) and isinstance(n.op, ast.Div))]
print("float constants or true divisions:", audit)
assert all(not v for v in audit.values())
assert S.self_test()
print("stage self-test passed")

tok = Tokenizer.from_file(folder + "/tokenizer.json")
t0 = time.perf_counter_ns()
m = IntGPT2(folder)
print("model: %d blocks, %d heads, width %d | weights read in %d s" % (m.layers, m.heads, m.width, (time.perf_counter_ns() - t0) // 10 ** 9))
print("weights address:", m.weights_address)
prompts = ["The capital of France is", "The Eiffel Tower is in the city of", "Two plus two equals",
           "The opposite of hot is", "The first president of the United States was George"]
block = (3 * m.layers + 5) // 10 or 1
receipts = {"weights": m.weights_address, "read_after_block": block, "prompts": []}
dtypes = set()
for p in prompts:
    ids = tok.encode(p).ids
    t0 = time.perf_counter_ns()
    scores, seen = m.forward(ids, read_after=block)
    dt = (time.perf_counter_ns() - t0) // 10 ** 6
    scores2, seen2 = m.forward(ids, read_after=block)
    same = bool((scores == scores2).all() and (seen == seen2).all())
    scores3, _ = m.forward(ids, replace=(block, len(ids) - 1, seen[-1]))
    unchanged = bool((scores3 == scores).all())
    dtypes |= {str(scores.dtype), str(seen.dtype)}
    nxt = m.choose(scores)
    rec = {"prompt": p, "tokens": ids, "next_token": nxt, "next_text": tok.decode([nxt]),
           "scores_address": m.address(scores), "hidden_address": m.address(seen),
           "same_on_second_run": same, "write_back_unchanged": unchanged, "milliseconds": dt}
    receipts["prompts"].append(rec)
    print("%-52s -> %-10r %5d ms | second run identical: %s | write-back identical: %s"
          % (p, tok.decode([nxt]), dt, same, unchanged))
assert dtypes == {"int64"}, dtypes
assert all(r["same_on_second_run"] and r["write_back_unchanged"] for r in receipts["prompts"])
receipts["array_types"] = sorted(dtypes)
json.dump(receipts, open(out, "w"), indent=1)
print("array types seen:", sorted(dtypes), "| wrote", out)
