import sys, json, os, glob

src = sys.argv[1]
cited = ("Scales.S1 Scales.S25 Scales.S18 Roots.T5 Places.T73 Places.T58 Closure.T25 "
         "Census.recon_of_parseval Census.block_of_quad Scales.S7 Scales.S17 Scales.S15 Scales.S14 "
         "Roots.T8 Places.T75 Places.T72 Parameters.T30 Parameters.T1 Group.T59 Glue.T84 Closure.T31 "
         "Closure.T27 Closure.T24 Closure.T23 Census.T22 Category.T35 Blocks.T21 Blocks.T17 Blocks.T12").split()
MARK = chr(92) + "coredata{"
decls, kinds, keys = {}, {}, set()
sample = None
for f in glob.glob(os.path.join(src, "**", "*.lex.tex"), recursive=True):
    t = open(f, encoding="utf-8").read()
    pos = 0
    while True:
        i = t.find(MARK, pos)
        if i < 0:
            break
        obj, end = json.JSONDecoder().raw_decode(t, i + len(MARK))
        pos = end
        keys |= set(obj.keys())
        if sample is None:
            sample = {k: (str(v)[:600]) for k, v in obj.items() if k != "declarations"}
        for d in obj.get("declarations", []):
            decls[d["name"]] = (os.path.basename(f), d)
            kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
print("top keys", keys)
print("sample non-decl fields", json.dumps(sample)[:2500])
print("kinds", kinds, "total", len(decls))
ax = {}
for n, (f, d) in decls.items():
    k = (d["policy"].get("kind"), tuple(d["policy"].get("axioms", [])))
    ax[k] = ax.get(k, 0) + 1
print("policies", ax)
for c in cited:
    n = "UorAtlas." + c
    if n in decls:
        f, d = decls[n]
        print(f"{c:28s} kind={d['kind']:10s} file={f} policy={d['policy']['kind']}")
    else:
        tail = c.split(".")[1]
        alt = [k for k in decls if k.endswith("." + tail)]
        print(f"{c:28s} MISSING  near={alt[:4]}")
