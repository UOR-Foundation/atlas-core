"""Feasibility probe for an integer-only forward pass. No floating-point values are created:
weights are read as raw 32-bit patterns and turned into fixed-point integers by integer shifts.

It measures three things on a local GPT-2 medium file:
  1. the weights can be read exactly as integers, and their content address;
  2. how much of each weight survives a given fixed-point precision (exactly, with counts);
  3. how long one layer's integer matrix products take for a 12-token prompt.
Usage: probe.py <model.safetensors>
"""
import sys, json, time
import numpy as np
import blake3

path = sys.argv[1]
FRAC = 24  # fixed point: an integer n stands for n / 2^24

with open(path, "rb") as f:
    n = int.from_bytes(f.read(8), "little")
    header = json.loads(f.read(n).decode("utf-8"))
    base = 8 + n
meta = {k: v for k, v in header.items() if k != "__metadata__"}
dtypes = sorted({v["dtype"] for v in meta.values()})
total = sum(int(np.prod(v["shape"], dtype=np.int64)) if v["shape"] else 1 for v in meta.values())
print("tensors:", len(meta), "| dtypes:", dtypes, "| values:", total)


def read_fixed(name):
    """Tensor as int64 fixed point, from the raw bit patterns. Round half to even. No floats."""
    v = meta[name]
    assert v["dtype"] == "F32"
    a, b = v["data_offsets"]
    bits = np.fromfile(path, dtype="<u4", count=(b - a) // 4, offset=base + a).astype(np.int64)
    sign = bits >> 31
    exp = (bits >> 23) & 255
    man = bits & 0x7FFFFF
    assert not (exp == 255).any(), "infinity or NaN in weights"
    man = np.where(exp == 0, man, man | (1 << 23))
    e = np.where(exp == 0, 1, exp) - 150 + FRAC  # value = man * 2^(e - FRAC)
    left = np.clip(e, 0, 40)
    right = np.clip(-e, 0, 62)
    up = man << left
    q = man >> right
    rem = man & ((np.int64(1) << right) - 1)
    half = np.where(right > 0, np.int64(1) << np.maximum(right - 1, 0), 0)
    round_up = (rem > half) | ((rem == half) & (right > 0) & ((q & 1) == 1))
    down = q + round_up.astype(np.int64)
    val = np.where(e >= 0, up, down)
    inexact = int(((e < 0) & (rem != 0)).sum())
    return np.where(sign == 1, -val, val).reshape(v["shape"]), inexact


names = sorted(meta)
w_name = next(k for k in names if k.endswith("h.0.mlp.c_fc.weight"))
p_name = next(k for k in names if k.endswith("h.0.mlp.c_proj.weight"))
a_name = next(k for k in names if k.endswith("h.0.attn.c_attn.weight"))
W1, in1 = read_fixed(w_name)
W2, in2 = read_fixed(p_name)
WA, in3 = read_fixed(a_name)
for nm, W, ix in ((w_name, W1, in1), (p_name, W2, in2), (a_name, WA, in3)):
    print("%-28s shape %-14s max |value| %.0f/2^%d  values not exactly representable at 2^-%d: %d of %d"
          % (nm, tuple(W.shape), int(np.abs(W).max()), FRAC, FRAC, ix, W.size))
print("content address of the integer tensor", w_name, ": blake3:" + blake3.blake3(W1.tobytes()).hexdigest())
print("integer dtype everywhere:", W1.dtype, W2.dtype, WA.dtype)

# timing: one layer's products for a 12-token prompt (activations as 2^-16 fixed point)
rng = np.random.default_rng(0)
T, d = 12, W1.shape[0]
x = rng.integers(-(1 << 18), 1 << 18, size=(T, d), dtype=np.int64)
t0 = time.time()
qkv = x @ WA
h = x @ W1
o = (h >> 24) @ W2
dt = time.time() - t0
bound = int(np.abs(x).max()) * int(np.abs(W1).max()) * d
print("one layer, 12 tokens, three integer products: %d ms | largest possible sum %d bits (limit 63)" % (int(dt * 1000), bound.bit_length()))
layers = len({k.split(".")[1] for k in names if k.startswith("h.")})
print("layers:", layers, "| estimated products for one 12-token forward pass: %d s" % int(dt * layers + 0.5))
