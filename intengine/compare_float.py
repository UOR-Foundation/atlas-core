"""Measure how closely the integer engine tracks the float model. This script is the measuring
instrument: it runs the float model in PyTorch, so it uses floating point by design. The engine
it measures (intgpt2.py, stages.py) uses none.

Reports, over a list of prompts: how often the two choose the same next token, where the integer
engine's choice ranks in the float model's ordering, and the largest gap between their scores.
Usage: compare_float.py <model folder> <facts.jsonl> <count> <out.json>
"""
import json, sys
import numpy as np
import torch
from transformers import AutoModelForCausalLM
from tokenizers import Tokenizer
from intgpt2 import IntGPT2
import stages as S

folder, facts, count, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
rows = [json.loads(l) for l in open(facts, encoding="utf-8") if l.strip()]
step = max(1, len(rows) // count)
prompts = [r["prompt"] for r in rows[::step]][:count]
tok = Tokenizer.from_file(folder + "/tokenizer.json")
ref = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True).eval()
eng = IntGPT2(folder)
same, ranks, gaps, top5 = 0, [], [], 0
for i, p in enumerate(prompts):
    ids = tok.encode(p).ids
    with torch.no_grad():
        fl = ref(torch.tensor([ids])).logits[0, -1].double().numpy()
    sc, _ = eng.forward(ids)
    it = int(np.argmax(sc))
    ft = int(np.argmax(fl))
    same += it == ft
    order = np.argsort(-fl)
    ranks.append(int(np.nonzero(order == it)[0][0]))
    top5 += set(np.argsort(-sc)[:5].tolist()) == set(order[:5].tolist())
    gaps.append(float(np.abs(sc.astype(np.float64) / 2.0 ** (S.A_BITS + S.W_BITS) - fl).max()))
    if i % 20 == 0:
        print("  %d/%d  %-44s int %-12r float %-12r" % (i, len(prompts), p[:44], tok.decode([it]), tok.decode([ft])), flush=True)
res = {"prompts": len(prompts), "same_next_token": int(same), "integer_choice_rank_in_float_order_max": max(ranks),
       "same_top_five_set": int(top5), "largest_score_gap": max(gaps), "median_score_gap": float(np.median(gaps))}
print(json.dumps(res, indent=1))
json.dump(res, open(out, "w"), indent=1)
