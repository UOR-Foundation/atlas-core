"""Save, for every fact the integer engine knows, the state at the last position after one block.
No statistic is computed here. Integers only.
Usage: save_states.py <model folder> <candidates.json> <cap> <block> <out prefix>
Writes <out prefix>.npy (facts x width, 64-bit integers) and <out prefix>.json (relation and subject per row).
"""
import json, sys
import numpy as np
import blake3
from tokenizers import Tokenizer
import stages as S
from intgpt2 import IntGPT2

folder, cand_path, CAP, BLOCK, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]


class Engine(IntGPT2):
    def forward_to(self, tokens, block):
        """Scores, and the residual stream at the last position after the given block."""
        T = len(tokens)
        x = S.v_round_shift(self.w["wte.weight"][tokens] + self.w["wpe.weight"][:T], S.W_BITS - S.A_BITS)
        kept = None
        for layer in range(self.layers):
            x = x + self._attend(self._norm(x, "h.%d.ln_1" % layer), layer)
            m = self._linear(self._norm(x, "h.%d.ln_2" % layer), "h.%d.mlp.c_fc.weight" % layer, "h.%d.mlp.c_fc.bias" % layer)
            x = x + self._linear(S.v_gelu(m), "h.%d.mlp.c_proj.weight" % layer, "h.%d.mlp.c_proj.bias" % layer)
            if layer + 1 == block:
                kept = x[-1].copy()
        last = self._norm(x[-1:], "ln_f")[0]
        return self.w["wte.weight"] @ last, kept


facts = json.load(open(cand_path, encoding="utf-8"))["candidates"][:CAP]
tok = Tokenizer.from_file(folder + "/tokenizer.json")
model = Engine(folder)
rows, meta = [], []
for n, f in enumerate(facts):
    ids = tok.encode(f["prompt"]).ids
    first = tok.encode(" " + f["answer"]).ids[0]
    scores, kept = model.forward_to(ids, BLOCK)
    if model.choose(scores) == first:
        rows.append(kept)
        meta.append({"relation": f["relation"], "subject": f["subject"], "first": first})
    if n % 25 == 0:
        print("read %d/%d known %d" % (n, len(facts), len(rows)), flush=True)
A = np.stack(rows).astype(np.int64)
np.save(out + ".npy", A)
json.dump({"model": folder, "weights": model.weights_address, "block": BLOCK, "rows": meta,
           "address": "blake3:" + blake3.blake3(A.tobytes()).hexdigest()}, open(out + ".json", "w"), indent=1)
print("wrote", out, A.shape, flush=True)
