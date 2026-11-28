"""Re-check the Atlas modules with Lean, strictly one process at a time, in dependency order.

Each module is compiled by `lean -R . -o <olean> <file>`, the same step the repository's own
verification record shows. Compiling sends every declaration through Lean's kernel.
A plain `lake build` ran many modules at once and exhausted this machine's memory.
Usage: python build_one_by_one.py   (from the atlas-verify folder)
"""
import os, re, subprocess, sys, time, glob

LEAN = os.path.expanduser("~/.elan/toolchains/leanprover--lean4---v4.32.2/bin/lean.exe")
OUT = "oleans"
os.makedirs(OUT, exist_ok=True)
files = {p[:-5].replace(os.sep, ".").replace("/", "."): p for p in glob.glob("LexLeanExample/**/*.lean", recursive=True)}
deps = {}
for m, p in files.items():
    with open(p, encoding="utf-8") as f:
        head = [next(f, "") for _ in range(120)]
    deps[m] = [d for d in re.findall(r"^(?:public )?import (LexLeanExample[\w.]*)", "".join(l for l in head if len(l) < 300), re.M) if d in files]
order, seen = [], set()


def visit(m):
    if m in seen:
        return
    seen.add(m)
    for d in sorted(deps[m]):
        visit(d)
    order.append(m)


for m in sorted(files):
    visit(m)
env = dict(os.environ, LEAN_PATH=os.path.abspath(OUT))
ok = fail = 0
for n, m in enumerate(order, 1):
    target = os.path.join(OUT, *m.split(".")) + ".olean"
    if os.path.exists(target):
        ok += 1
        print(f"have {n}/{len(order)} {m}", flush=True)
        continue
    os.makedirs(os.path.dirname(target), exist_ok=True)
    t = time.time()
    r = subprocess.run([LEAN, "-R", ".", "-o", target, files[m]], env=env, capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(target):
        ok += 1
        print(f"ok {n}/{len(order)} {m} {time.time() - t:.0f}s", flush=True)
    else:
        fail += 1
        if os.path.exists(target):
            os.remove(target)
        print(f"FAIL {n}/{len(order)} {m} exit {r.returncode}: {(r.stderr or r.stdout)[-400:]}", flush=True)
        break  # later modules depend on this one
print(f"done modules={len(order)} ok={ok} failures={fail}", flush=True)
