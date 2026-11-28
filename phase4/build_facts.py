"""Build facts.jsonl from the relation files of evandez/relations (data/factual).
One row per sample, using each relation's first prompt template.
Usage: build_facts.py <dir of relation json files> <out.jsonl>"""
import sys, json, glob, os

src, out = sys.argv[1], sys.argv[2]
n = 0
with open(out, "w", encoding="utf-8", newline="\n") as w:
    for f in sorted(glob.glob(os.path.join(src, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        tpl = d["prompt_templates"][0]
        seen = set()
        for s in d["samples"]:
            subj, obj = s["subject"].strip(), s["object"].strip()
            if not subj or not obj or subj in seen:
                continue
            seen.add(subj)
            w.write(json.dumps({"subject": subj, "prompt": tpl.format(subj), "answer": obj,
                                "relation": os.path.basename(f)[:-5]}, ensure_ascii=False) + "\n")
            n += 1
print("wrote", n, "facts to", out)
