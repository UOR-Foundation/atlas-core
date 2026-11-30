"""Exact alignment of a code to data. Integers only: no floating-point value is created.

A code of 96 vectors in 8 dimensions is turned, separately in each 8-dimensional chunk of the state,
by a rotation that is EXACTLY orthogonal: an integer matrix N and an integer D with N N^T = D*D*I.
The rotation is built by a greedy search from a fixed menu of exact moves:
  - plane rotations with cosine and sine (3/5, 4/5) or (5/13, 12/13), in every arrangement and sign;
  - quarter turns in a plane; the flip of one axis.
At each step the move that most raises the fit is taken; the search stops when no move raises it,
after MAX_STEPS moves, or when D would pass D_MAX. Ties go to the first move in the fixed order.
The fit, for vectors x of the fitting set, is the sum over x of the largest squared inner product
with a turned code vector, which is what one stage of nearest-cell coding with a free gain keeps.
It is compared between moves as an exact fraction. Every code vector must have the same length.
"""
import numpy as np
import stages as S

I64 = np.int64
D_MAX = 1 << 19
MAX_STEPS = 16
TRIPLES = ((3, 4, 5), (5, 12, 13))


def moves():
    out = []
    for i in range(8):
        for j in range(i + 1, 8):
            for a, b, h in TRIPLES:
                for c, s in ((a, b), (a, -b), (b, a), (b, -a)):
                    out.append(("turn", i, j, c, s, h))
            out.append(("turn", i, j, 0, 1, 1))
            out.append(("turn", i, j, 0, -1, 1))
    for i in range(8):
        out.append(("flip", i, i, 0, 0, 1))
    return out


MOVES = moves()


def apply_move(B, mv):
    """B holds the turned code vectors as rows, scaled by D. Returns the rows after the move, scaled by D*h."""
    kind, i, j, c, s, h = mv
    out = B * h
    if kind == "flip":
        out[:, i] = -B[:, i]
    else:
        out[:, i] = c * B[:, i] - s * B[:, j]
        out[:, j] = s * B[:, i] + c * B[:, j]
    return out


def kept(X, B):
    """Sum over the rows x of X of the largest squared inner product with a row of B. A Python integer."""
    top = np.abs(X @ B.T).max(1)
    return sum(int(v) * int(v) for v in top)


def fit_chunk(X, book):
    """X: fitting vectors of one chunk (n, 8). book: (96, 8). Returns B (96, 8) scaled by D, the matrix N, D, and the moves taken."""
    assert int(np.abs(X).max()) < (1 << 26), "state too large for exact 64-bit sums"
    B, N, D, taken = book.copy(), np.eye(8, dtype=I64), 1, []
    best = kept(X, B)
    for _ in range(MAX_STEPS):
        pick = None
        for n, mv in enumerate(MOVES):
            h = mv[5]
            if D * h > D_MAX:
                continue
            v = kept(X, apply_move(B, mv))
            # compare v / (D*h)^2 with the current best / D_best^2, exactly
            cur, cur_d = (best, D) if pick is None else (pick[1], pick[2])
            if v * cur_d * cur_d > cur * (D * h) * (D * h):
                pick = (n, v, D * h)
        if pick is None:
            break
        mv = MOVES[pick[0]]
        B, N = apply_move(B, mv), apply_move(N.T.copy(), mv).T
        best, D = pick[1], pick[2]
        taken.append(pick[0])
    return B, N, D, taken


def fit_book(chunks, book):
    """chunks: (n, C, 8) fitting vectors. Returns turned books (C, 96, 8), D (C,), matrices N (C, 8, 8), moves."""
    norms = (book * book).sum(1)
    assert len(set(norms.tolist())) == 1, "aligned codes need vectors of one length"
    Bs, Ds, Ns, Ms = [], [], [], []
    for c in range(chunks.shape[1]):
        B, N, D, taken = fit_chunk(chunks[:, c, :], book)
        P = N.astype(object) @ N.T.astype(object)
        assert all(int(P[a][b]) == (D * D if a == b else 0) for a in range(8) for b in range(8)), "rotation is not exact"
        assert (B == book @ N.T).all()
        Bs.append(B), Ds.append(D), Ns.append(N), Ms.append(taken)
    return np.stack(Bs), np.array(Ds, dtype=I64), np.stack(Ns), Ms


def identity_book(book, count):
    return np.broadcast_to(book, (count,) + book.shape).copy(), np.ones(count, dtype=I64)


def encode(x, Bs, Ds, norm, stages):
    """Nearest-cell coding with a gain in 64ths, each chunk against its own turned code. One rounding per product."""
    chunks = x.reshape(-1, 8)
    rows = np.arange(len(chunks))
    recon = np.zeros_like(chunks)
    res = chunks.copy()
    for _ in range(stages):
        s = np.einsum("ci,cki->ck", res, Bs)
        k = s.argmax(1)
        gain = S.v_div_round(s[rows, k] * 64, norm * Ds)
        part = S.v_div_round(gain[:, None] * Bs[rows, k], (64 * Ds)[:, None])
        recon += part
        res -= part
    return recon.reshape(-1)


def left_over(states, mean, Bs, Ds, norm, stages):
    """Exact squared distance between each state and its coded form, summed. A Python integer."""
    total = 0
    for st in states:
        d = (st - mean) - encode(st - mean, Bs, Ds, norm, stages)
        total += sum(int(v) * int(v) for v in d)
    return total
