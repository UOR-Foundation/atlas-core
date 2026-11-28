"""Render the type (statement) of named declarations from LexLean core-module data.
Usage: show.py <src dir> <maxchars> Name1 Name2 ...   (names without the UorAtlas. prefix)
With the single name KINDS, print the node-kind census of one module instead."""
import sys, json, os, glob, collections

sys.setrecursionlimit(100000)
src, maxc, want = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
MARK = chr(92) + "coredata{"
mods = []
for f in glob.glob(os.path.join(src, "**", "*.lex.tex"), recursive=True):
    t = open(f, encoding="utf-8").read()
    i = t.find(MARK)
    if i < 0:
        continue
    obj, _ = json.JSONDecoder().raw_decode(t, i + len(MARK))
    mods.append((os.path.basename(f), obj))

if want == ["KINDS"]:
    c = collections.Counter()
    ex = {}
    for f, o in mods[:3]:
        for n in o["nodes"]:
            c[n["k"]] += 1
            ex.setdefault(n["k"], n)
    print(c)
    for k, v in ex.items():
        print(k, json.dumps(v)[:300])
    sys.exit()

INFIX = {"HAdd.hAdd": "+", "HMul.hMul": "*", "HSub.hSub": "-", "HDiv.hDiv": "/", "HMod.hMod": "%",
         "HPow.hPow": "^", "Eq": "=", "LT.lt": "<", "LE.le": "<=", "And": "/\\", "Or": "\\/",
         "Ne": "!=", "Iff": "<->", "GE.ge": ">=", "GT.gt": ">", "Membership.mem": "in?"}
NARGS = {"HAdd.hAdd": 6, "HMul.hMul": 6, "HSub.hSub": 6, "HDiv.hDiv": 6, "HMod.hMod": 6, "HPow.hPow": 6,
         "Eq": 3, "LT.lt": 4, "LE.le": 4, "And": 2, "Or": 2, "Ne": 3, "Iff": 2, "GE.ge": 4, "GT.gt": 4}


def render(nodes, idx):
    memo = {}

    def spine(i):
        args = []
        while nodes[i]["k"] == "a":
            args.append(nodes[i]["x"])
            i = nodes[i]["f"]
        return i, args[::-1]

    def go(i, ctx, depth=0):
        n = nodes[i]
        k = n["k"]
        if k == "c":
            return n["n"]
        if k == "a":
            h, args = spine(i)
            hn = nodes[h]
            if hn["k"] == "c":
                name = hn["n"]
                if name == "OfNat.ofNat" and len(args) == 3:
                    return go(args[1], ctx)
                if name in INFIX and len(args) == NARGS.get(name, -1):
                    return "(" + go(args[-2], ctx) + " " + INFIX[name] + " " + go(args[-1], ctx) + ")"
                if name == "Not" and len(args) == 1:
                    return "~" + go(args[0], ctx)
            return "(" + go(h, ctx) + " " + " ".join(go(a, ctx) for a in args) + ")"
        if k in ("p", "l"):
            nm = (n.get("n") or "x").split(".")[-1]
            nm = f"{nm}{len(ctx)}"
            ty = go(n["t"], ctx)
            body = go(n["v"], ctx + [nm])
            if k == "p":
                # non-dependent arrow when the body does not mention the binder
                if nm not in body:
                    return f"({ty} -> {body})"
                return f"(ALL {nm} : {ty}, {body})"
            return f"(fun {nm} : {ty} => {body})"
        if k == "b":
            j = n["i"]
            return ctx[-1 - j] if j < len(ctx) else f"#{j}"
        if k == "n":
            return str(n["v"])
        if k == "s":
            return "Sort"
        if k == "j":
            return f"({go(n['x'], ctx)}).{n['i']}"
        if k == "e":
            nm = f"{(n.get('n') or 'h')}{len(ctx)}"
            return f"(let {nm} := {go(n['v'], ctx)}; {go(n['body'], ctx + [nm])})"
        return "<" + k + ":" + json.dumps(n)[:80] + ">"

    return go(idx, [])


for f, o in mods:
    for d in o["declarations"]:
        short = d["name"].replace("UorAtlas.", "")
        if short in want:
            try:
                s = render(o["nodes"], d["type"])
            except Exception as e:
                s = f"RENDER-ERROR {type(e).__name__} {e}"
            print(f"## {short} [{d['kind']}] in {f}\n{s[:maxc]}\n")
