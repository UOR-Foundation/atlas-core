"""Protocol search for the next round, not a test of the hypothesis. Integers only.

The first code test fixed the block to patch by a rule, and the model's own state then transferred
too rarely for the gate to open. This scan measures, on a selection half of the subjects that the
next round will not test on, how often a model's own state transfers when written after each block.
Usage: layer_scan.py <model folder> <candidates.json> <pairs per block> <out.json>
"""
import json, random, sys
import numpy as np
from tokenizers import Tokenizer
import stages as S
from intgpt2 import IntGPT2

folder, cand_path, PAIRS, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
P = lambda *a: print(*a, flush=True)


class Engine(IntGPT2):
    def forward_all(self, tokens, pos):
        """Scores, and the residual stream at one position after every block."""
        T = len(tokens)
        x = S.v_round_shift(self.w["wte.weight"][tokens] + self.w["wpe.weight"][:T], S.W_BITS - S.A_BITS)
        seen = []
        for layer in range(self.layers):
            x = x + self._attend(self._norm(x, "h.%d.ln_1" % layer), layer)
            m = self._linear(self._norm(x, "h.%d.ln_2" % layer), "h.%d.mlp.c_fc.weight" % layer, "h.%d.mlp.c_fc.bias" % layer)
            x = x + self._linear(S.v_gelu(m), "h.%d.mlp.c_proj.weight" % layer, "h.%d.mlp.c_proj.bias" % layer)
            seen.append(x[pos].copy())
        last = self._norm(x[-1:], "ln_f")[0]
        return self.w["wte.weight"] @ last, seen


facts = json.load(open(cand_path, encoding="utf-8"))["candidates"]
subjects = sorted({f["subject"] for f in facts})
random.Random(999).shuffle(subjects)
selection = set(subjects[: len(subjects) // 2])
json.dump(sorted(selection), open(out.replace(".json", "-selection-subjects.json"), "w"))
facts = [f for f in facts if f["subject"] in selection]
tok = Tokenizer.from_file(folder + "/tokenizer.json")
m = Engine(folder)
known = []
for n, f in enumerate(facts):
    enc = tok.encode(f["prompt"])
    end = f["prompt"].rfind(f["subject"]) + len(f["subject"])
    pos = max(i for i, (a, b) in enumerate(enc.offsets) if b <= end and b > a)
    first = tok.encode(" " + f["answer"]).ids[0]
    scores, seen = m.forward_all(enc.ids, pos)
    if m.choose(scores) == first:
        known.append({"ids": enc.ids, "pos": pos, "first": first, "states": seen, "relation": f["relation"], "subject": f["subject"],
                      "subject_is_last_token": pos == len(enc.ids) - 1})
    if n % 25 == 0:
        P("  read %d/%d, known %d" % (n, len(facts), len(known)))
pairs = [(a, b) for a in known for b in known
         if a["relation"] == b["relation"] and a["subject"] != b["subject"] and a["first"] != b["first"]]
random.Random(5).shuffle(pairs)
pairs = pairs[:PAIRS]
P("selection facts known:", len(known), "| pairs per block:", len(pairs))
res = {"model": folder, "pairs": len(pairs), "hits_by_block": {}}
for block in range(1, m.layers + 1):
    h = 0
    for a, b in pairs:
        scores, _ = m.forward(b["ids"], replace=(block, b["pos"], a["states"][block - 1]))
        h += m.choose(scores) == a["first"]
    res["hits_by_block"][block] = h
    P("block %2d: own state transfers in %d of %d" % (block, h, len(pairs)))
json.dump(res, open(out, "w"), indent=1)
P("wrote", out)
