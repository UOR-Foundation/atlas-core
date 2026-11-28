"""Is the GPT-3 / Atlas number match more than chance?

Atlas set, fixed before counting: the parameter chain D2..D8 plus the counts the explorer names.
Null: random sets of the same size drawn from the integers 2^a * 3^b between 3 and 16384,
the pool that both transformer settings and Atlas counts mostly come from.
Usage: coincidence.py <dir of config.json files>"""
import sys, json, glob, os, random

ATLAS = {3, 4, 8, 24, 96, 128, 12288, 12, 48, 120, 240, 256, 4608}
models = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.json"))):
    c = json.load(open(f, encoding="utf-8"))
    w = c.get("hidden_size", c.get("n_embd", c.get("d_model")))
    L = c.get("num_hidden_layers", c.get("n_layer"))
    h = c.get("num_attention_heads", c.get("n_head"))
    if w and L and h:
        models[os.path.basename(f)[:-5]] = (w, L, h)
models["GPT-3 davinci (Brown et al. 2020, Table 2.1; not a fetched config)"] = (12288, 96, 96)

pool = sorted({2 ** a * 3 ** b for a in range(15) for b in range(9) if 3 <= 2 ** a * 3 ** b <= 16384})
vals = [v for m in models.values() for v in m]
print(len(models), "models,", len(vals), "settings (width, layers, heads)")
print("settings of the form 2^a*3^b: %d of %d" % (sum(v in pool for v in vals), len(vals)))
print("Atlas numbers of the form 2^a*3^b: %d of %d" % (len(ATLAS & set(pool)), len(ATLAS)), "; pool size", len(pool))


def stats(S):
    any_hit = sum(any(v in S for v in m) for m in models.values())
    double = sum((m[0] in S) and (m[1] in S or m[2] in S) for m in models.values())
    total = sum(v in S for v in vals)
    return any_hit, double, total


obs = stats(ATLAS)
print("Atlas set: models with any hit %d, models with width AND (layers or heads) hit %d, total hits %d" % obs)
for n, m in models.items():
    hit = [v for v in m if v in ATLAS]
    if hit:
        print("   ", n, m, "hits", hit)

rng = random.Random(0)
k = len(ATLAS & set(pool))
null = [stats(set(rng.sample(pool, k))) for _ in range(20000)]
for i, name in enumerate(("models with any hit", "models with a width-plus-depth double hit", "total hits")):
    xs = sorted(n[i] for n in null)
    p = sum(x >= obs[i] for x in xs) / len(xs)
    print("%s: observed %d, null median %d, null 95th percentile %d, share of random sets doing at least as well %.3f"
          % (name, obs[i], xs[len(xs) // 2], xs[int(0.95 * len(xs))], p))
# how special is GPT-3's double hit?
g = models[[n for n in models if n.startswith("GPT-3")][0]]
p = sum((g[0] in S) and (g[1] in S) for S in (set(rng.sample(pool, k)) for _ in range(20000))) / 20000
print("share of random sets that contain both 12288 and 96: %.4f" % p)
print("widths equal to heads x a power of two: %d of %d" % (
    sum((w % h == 0) and ((w // h) & (w // h - 1) == 0) for w, L, h in models.values()), len(models)))
