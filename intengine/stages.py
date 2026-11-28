"""The integer stages of the engine. Integers only: no floating-point value is created here.

Each stage has two forms that must agree exactly:
  - a scalar reference on Python integers, written to mirror the LexLean definition line for line;
  - an array form on 64-bit integers, used by the engine.
Conventions, following Hologram's engine and uor-matmul: accumulate products exactly, round once,
half to even. Weights of a selection are in units of 2^-30.

Units: activations 2^-12 (A), weights 2^-20 (W), exponents 2^-16 (E), shares 2^-30 (ONE).
"""
import numpy as np

A_BITS, W_BITS, E_BITS, ONE_BITS = 12, 20, 16, 30
ONE = 1 << ONE_BITS
LN2_E = 45426            # ln 2 in units of 2^-16, rounded once (0.693147... * 65536 = 45426.09)
HORNER_TERMS = 12
GELU_CUBE = 46887        # 0.044715 in units of 2^-20, rounded once
GELU_SCALE = 836643      # sqrt(2/pi) in units of 2^-20, rounded once; checked in self_test
GELU_LIMIT = 8 << A_BITS  # beyond 8 the curve is its asymptote, by definition of this stage
EPS_LN = 168             # 1e-5 in units of 2^-24, rounded once


# ---------------------------------------------------------------- scalar reference (mirrors LexLean)
def round_shift(x, k):
    """x / 2^k for x >= 0, rounded half to even."""
    if k == 0:
        return x
    p = 1 << k
    q, r = x // p, x % p
    h = p // 2
    return q + 1 if (r > h or (r == h and q % 2 == 1)) else q


def div_round(n, d):
    """n / d for n >= 0, d > 0, rounded half to even."""
    q, r = n // d, n % d
    return q + 1 if (2 * r > d or (2 * r == d and q % 2 == 1)) else q


def int_root(n, bits=40):
    """Largest r with r*r <= n, found bit by bit from the top."""
    r = 0
    for b in range(bits - 1, -1, -1):
        c = r + (1 << b)
        if c * c <= n:
            r = c
    return r


def horner(r, j, fuel):
    """Nested form of exp(-r) for 0 <= r < ln 2, r in units of 2^-16; result in units of 2^-30."""
    if fuel == 0:
        return ONE
    return ONE - div_round(r * horner(r, j + 1, fuel - 1), j * 65536)


def exp_neg(t):
    """exp(-t) for t >= 0 in units of 2^-16; result in units of 2^-30."""
    k, r = t // LN2_E, t % LN2_E
    return round_shift(horner(r, 1, HORNER_TERMS), k)


def tanh_pos(u):
    """tanh(u) for u >= 0 in units of 2^-12; result in units of 2^-30."""
    e = exp_neg(32 * u)
    return div_round((ONE - e) * ONE, ONE + e)


def gelu_inner(x):
    """sqrt(2/pi) * (x + 0.044715 x^3) for 0 <= x < 8, x in units of 2^-12; same units."""
    cube = round_shift(x * x * x * GELU_CUBE, 2 * A_BITS + W_BITS)
    return round_shift((x + cube) * GELU_SCALE, W_BITS)


def gelu_pos(x):
    """GELU (tanh form) of x >= 0, units of 2^-12."""
    if x >= GELU_LIMIT:
        return x
    return round_shift(x * (ONE + tanh_pos(gelu_inner(x))), ONE_BITS + 1)


def gelu_neg(x):
    """Magnitude of GELU(-x) for x >= 0; the value itself is minus this. Units of 2^-12."""
    if x >= GELU_LIMIT:
        return 0
    return round_shift(x * (ONE - tanh_pos(gelu_inner(x))), ONE_BITS + 1)


# ---------------------------------------------------------------- array forms (64-bit integers)
I64 = np.int64


def v_round_shift(x, k):
    """Signed arrays; k a non-negative integer or array. Half to even, symmetric in sign."""
    x = np.asarray(x, dtype=I64)
    k = np.asarray(k, dtype=I64)
    kk = np.minimum(k, 62)
    m = np.abs(x)
    q = m >> kk
    r = m & ((I64(1) << kk) - 1)
    h = np.where(kk > 0, I64(1) << np.maximum(kk - 1, 0), 0)
    up = (kk > 0) & ((r > h) | ((r == h) & ((q & 1) == 1)))
    out = q + up.astype(I64)
    out = np.where(k > 62, 0, out)
    return np.where(x < 0, -out, out)


def v_div_round(n, d):
    """Signed numerators, positive denominators (integer or array). Half to even."""
    n = np.asarray(n, dtype=I64)
    d = np.asarray(d, dtype=I64)
    m = np.abs(n)
    q = m // d
    r = m - q * d
    up = (2 * r > d) | ((2 * r == d) & ((q & 1) == 1))
    out = q + up.astype(I64)
    return np.where(n < 0, -out, out)


def v_exp_neg(t):
    t = np.asarray(t, dtype=I64)
    k = t // LN2_E
    r = t - k * LN2_E
    p = np.full(t.shape, ONE, dtype=I64)
    for j in range(HORNER_TERMS, 0, -1):
        p = ONE - v_div_round(r * p, j * 65536)
    return v_round_shift(p, k)


def v_tanh_pos(u):
    e = v_exp_neg(32 * np.asarray(u, dtype=I64))
    return v_div_round((ONE - e) * ONE, ONE + e)


def v_gelu(x):
    """Signed array in units of 2^-12."""
    x = np.asarray(x, dtype=I64)
    m = np.abs(x)
    inside = m < GELU_LIMIT
    mm = np.where(inside, m, 0)
    cube = v_round_shift(mm * mm * mm * GELU_CUBE, 2 * A_BITS + W_BITS)
    inner = v_round_shift((mm + cube) * GELU_SCALE, W_BITS)
    th = v_tanh_pos(inner)
    pos = v_round_shift(mm * (ONE + th), ONE_BITS + 1)
    negm = v_round_shift(mm * (ONE - th), ONE_BITS + 1)
    out = np.where(x >= 0, np.where(inside, pos, m), np.where(inside, -negm, 0))
    return out.astype(I64)


def self_test():
    """Array forms equal the scalar reference; constants are the stated roundings. Integers only."""
    import random
    rng = random.Random(0)
    # sqrt(2/pi) * 2^20, from integer bounds on pi (3.14159265358979 < pi < 3.14159265358980)
    lo = int_root((2 << 80) * 10 ** 14 // 314159265358980, 60)   # floor of 2^40 * sqrt(2/pi_hi)
    hi = int_root((2 << 80) * 10 ** 14 // 314159265358979, 60) + 1
    assert round_shift(lo, 20) == GELU_SCALE == round_shift(hi, 20), (lo, hi)
    assert div_round(44715 << W_BITS, 10 ** 6) == GELU_CUBE          # 0.044715 * 2^20
    assert div_round(1 << 24, 10 ** 5) == EPS_LN                     # 1e-5 * 2^24
    # ln 2 = sum over k of 1 / (k 2^k); the tail after 70 terms is below 2^-70
    ln2_lo = sum((1 << 90) // (k << k) for k in range(1, 71))        # floor sum, scaled by 2^90
    assert round_shift(ln2_lo, 90 - E_BITS) == LN2_E == round_shift(ln2_lo + 71 + (1 << 20), 90 - E_BITS)
    xs = [rng.randrange(0, 1 << 40) for _ in range(4000)] + list(range(0, 600))
    for k in (0, 1, 2, 3, 8, 11, 20, 31, 40):
        a = np.array(xs, dtype=I64)
        assert v_round_shift(a, k).tolist() == [round_shift(x, k) for x in xs]
        assert v_round_shift(-a, k).tolist() == [-round_shift(x, k) for x in xs]
    for d in (1, 2, 3, 7, 768, 65536, 12 * 65536, ONE + 12345):
        a = np.array(xs, dtype=I64)
        assert v_div_round(a, d).tolist() == [div_round(x, d) for x in xs]
        assert v_div_round(-a, d).tolist() == [-div_round(x, d) for x in xs]
    ts = [rng.randrange(0, 40 * 65536) for _ in range(3000)] + list(range(0, 300)) + [LN2_E - 1, LN2_E, LN2_E + 1, 62 * LN2_E, 70 * LN2_E]
    assert v_exp_neg(np.array(ts, dtype=I64)).tolist() == [exp_neg(t) for t in ts]
    us = [rng.randrange(0, 12 << A_BITS) for _ in range(3000)] + list(range(0, 300))
    assert v_tanh_pos(np.array(us, dtype=I64)).tolist() == [tanh_pos(u) for u in us]
    gs = [rng.randrange(0, 10 << A_BITS) for _ in range(3000)] + list(range(0, 300)) + [GELU_LIMIT - 1, GELU_LIMIT, GELU_LIMIT + 1]
    assert v_gelu(np.array(gs, dtype=I64)).tolist() == [gelu_pos(x) for x in gs]
    assert v_gelu(-np.array(gs, dtype=I64)).tolist() == [-gelu_neg(x) for x in gs]
    for n in [rng.randrange(0, 1 << 70) for _ in range(2000)] + list(range(0, 300)):
        r = int_root(n, 40)
        assert r * r <= n < (r + 1) * (r + 1)
    return True


if __name__ == "__main__":
    print("stage self-test passed:", self_test())
    print("exp_neg(0), exp_neg(65536) [units 2^-30]:", exp_neg(0), exp_neg(65536), "| e^-1 * 2^30 is 395007542.9")
    print("tanh_pos(4096) [units 2^-30]:", tanh_pos(4096), "| tanh(1) * 2^30 is 817756196.3")
    print("gelu_pos(4096), gelu_neg(4096) [units 2^-12]:", gelu_pos(4096), gelu_neg(4096), "| gelu(1) * 4096 is 3446.4, gelu(-1) is -649.6")
