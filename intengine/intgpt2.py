"""An integer-only forward pass for GPT-2. No floating-point value is created anywhere in this file.

Weights are read as raw 32-bit patterns and turned into fixed-point integers once, half to even.
Every product is accumulated exactly in 64-bit integers and rounded once. The inexact stages
(rounding, division, square root, exponential, activation) are the ones in stages.py, whose scalar
forms are pinned to the LexLean definitions in Stages.lex.tex by kernel-checked theorems.

Units: activations 2^-12, weights 2^-20, selection scores 2^-16, selection shares 2^-30.
The engine can read the residual stream after any block and can replace it at one position.
"""
import json
import numpy as np
import blake3
import stages as S

I64 = np.int64
LIMIT = 1 << 62


def _read_fixed(path, base, entry, frac):
    """A float32 tensor as fixed-point int64, from its bit patterns. Round half to even."""
    a, b = entry["data_offsets"]
    bits = np.fromfile(path, dtype="<u4", count=(b - a) // 4, offset=base + a).astype(I64)
    sign = bits >> 31
    exp = (bits >> 23) & 255
    man = bits & 0x7FFFFF
    if (exp == 255).any():
        raise ValueError("infinity or NaN in weights")
    man = np.where(exp == 0, man, man | (1 << 23))
    e = np.where(exp == 0, 1, exp) - 150 + frac
    up = man << np.clip(e, 0, 38)
    down = S.v_round_shift(man, np.clip(-e, 0, 62))
    val = np.where(e >= 0, up, down)
    return np.where(sign == 1, -val, val).reshape(entry["shape"])


class IntGPT2:
    def __init__(self, folder):
        cfg = json.load(open(folder + "/config.json", encoding="utf-8"))
        self.layers, self.heads, self.width = cfg["n_layer"], cfg["n_head"], cfg["n_embd"]
        path = folder + "/model.safetensors"
        with open(path, "rb") as f:
            n = int.from_bytes(f.read(8), "little")
            header = json.loads(f.read(n).decode("utf-8"))
        base = 8 + n
        meta = {k: v for k, v in header.items() if k != "__metadata__"}
        self.w = {}
        h = blake3.blake3()
        for name in sorted(meta):
            if meta[name]["dtype"] != "F32" or name.endswith(".attn.bias") or name.endswith(".masked_bias"):
                continue
            key = name[len("transformer."):] if name.startswith("transformer.") else name
            t = _read_fixed(path, base, meta[name], S.W_BITS)
            self.w[key] = t
            h.update(key.encode("utf-8"))
            h.update(t.tobytes())
        self.weights_address = "blake3:" + h.hexdigest()

    # ---- stages built from the proved primitives
    def _linear(self, x, wname, bname):
        W, b = self.w[wname], self.w[bname]
        if int(np.abs(x).max()) * int(np.abs(W).max()) * W.shape[0] >= LIMIT:
            raise OverflowError("a product sum could leave 62 bits: " + wname)
        return S.v_round_shift(x @ W + (b << S.A_BITS), S.W_BITS)

    def _norm(self, x, prefix):
        g, b = self.w[prefix + ".weight"], self.w[prefix + ".bias"]
        d = x.shape[-1]
        out = np.empty_like(x)
        for i in range(x.shape[0]):
            row = x[i]
            mean = S.div_round(abs(int(row.sum())), d) * (1 if int(row.sum()) >= 0 else -1)
            c = row - mean
            if int(np.abs(c).max()) ** 2 * d >= LIMIT:
                raise OverflowError("sum of squares could leave 62 bits")
            var = S.div_round(int((c * c).sum()), d)
            root = S.int_root((var + S.EPS_LN) << (2 * S.A_BITS), 40)
            out[i] = S.v_div_round(c * g * 16, root) + S.v_round_shift(b, S.W_BITS - S.A_BITS)
        return out

    def _attend(self, a, layer):
        T, d, H = a.shape[0], self.width, self.heads
        qkv = self._linear(a, "h.%d.attn.c_attn.weight" % layer, "h.%d.attn.c_attn.bias" % layer)
        q, k, v = (qkv[:, j * d:(j + 1) * d].reshape(T, H, d // H).transpose(1, 0, 2) for j in range(3))
        scores = S.v_round_shift(q @ k.transpose(0, 2, 1), 2 * S.A_BITS - S.E_BITS + 3)  # also divides by 8 = sqrt(64)
        if d // H != 64:
            raise ValueError("this engine divides scores by 8, which is exact only for heads of 64")
        mask = np.tril(np.ones((T, T), dtype=bool))[None]
        top = np.where(mask, scores, -LIMIT).max(axis=2, keepdims=True)
        share = np.where(mask, S.v_exp_neg(np.where(mask, top - scores, 0)), 0)
        total = share.sum(axis=2, keepdims=True)
        ctx = S.v_div_round(share @ v, total)  # shares 2^-30 times values 2^-12, divided by shares
        merged = ctx.transpose(1, 0, 2).reshape(T, d)
        return self._linear(merged, "h.%d.attn.c_proj.weight" % layer, "h.%d.attn.c_proj.bias" % layer)

    def forward(self, tokens, read_after=None, replace=None):
        """Next-token scores for the last position.
        read_after: block number whose output residual stream is returned for every position.
        replace: (block number, position, vector) written into the residual stream after that block."""
        T = len(tokens)
        x = S.v_round_shift(self.w["wte.weight"][tokens] + self.w["wpe.weight"][:T], S.W_BITS - S.A_BITS)
        seen = None
        for layer in range(self.layers):
            x = x + self._attend(self._norm(x, "h.%d.ln_1" % layer), layer)
            m = self._linear(self._norm(x, "h.%d.ln_2" % layer), "h.%d.mlp.c_fc.weight" % layer, "h.%d.mlp.c_fc.bias" % layer)
            x = x + self._linear(S.v_gelu(m), "h.%d.mlp.c_proj.weight" % layer, "h.%d.mlp.c_proj.bias" % layer)
            if replace is not None and replace[0] == layer + 1:
                x = x.copy()
                x[replace[1]] = np.asarray(replace[2], dtype=I64)
            if read_after == layer + 1:
                seen = x.copy()
        last = self._norm(x[-1:], "ln_f")[0]
        E = self.w["wte.weight"]
        if int(np.abs(last).max()) * int(np.abs(E).max()) * self.width >= LIMIT:
            raise OverflowError("final product could leave 62 bits")
        scores = E @ last
        return scores, seen

    @staticmethod
    def choose(scores):
        """Index of the largest score, lowest index on ties."""
        return int(np.argmax(scores))

    @staticmethod
    def address(array):
        return "blake3:" + blake3.blake3(np.ascontiguousarray(array, dtype=I64).tobytes()).hexdigest()
