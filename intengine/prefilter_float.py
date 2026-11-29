"""Candidate finder. A tool, not a measurement: it uses the float model in PyTorch to find facts a
model probably knows, so the slow integer engine does not have to read every fact. Whether a fact
is known is still decided by the integer engine alone, in code_test.py.

Keeps relations with at least 20 different answers. Writes the facts whose first answer token the
float model predicts, in a fixed shuffled order.
Usage: prefilter_float.py <model folder> <facts.jsonl> <out candidates.json>
"""
import json, random, sys
import torch
from transformers import AutoModelForCausalLM
from tokenizers import Tokenizer

folder, facts_path, out = sys.argv[1:4]
rows = [json.loads(l) for l in open(facts_path, encoding="utf-8") if l.strip()]
by = {}
for r in rows:
    by.setdefault(r["relation"], []).append(r)
keep = sorted(k for k, v in by.items() if len({x["answer"] for x in v}) >= 20)
facts = [r for k in keep for r in by[k]]
tok = Tokenizer.from_file(folder + "/tokenizer.json")
ref = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True).eval()
cand = []
for n, f in enumerate(facts):
    ids = tok.encode(f["prompt"]).ids
    first = tok.encode(" " + f["answer"]).ids[0]
    with torch.no_grad():
        nxt = int(ref(torch.tensor([ids])).logits[0, -1].argmax())
    if nxt == first:
        cand.append(f)
    if n % 1000 == 0:
        print("  %d/%d candidates %d" % (n, len(facts), len(cand)), flush=True)
random.Random(11).shuffle(cand)
per = {}
for c in cand:
    per[c["relation"]] = per.get(c["relation"], 0) + 1
json.dump({"relations_kept": keep, "facts_scanned": len(facts), "candidates": cand}, open(out, "w"))
print("relations kept:", len(keep), "| facts scanned:", len(facts), "| candidates:", len(cand))
print("candidates per relation:", dict(sorted(per.items(), key=lambda kv: -kv[1])))
