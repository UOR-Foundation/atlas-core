import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
a = "## Strongest claim the evidence supports"
b = """## Does an integer-only representation enable the result?

Short answer: it is needed for determinism, addressing and proof, and it does not by itself decide the claim. The missing piece is a statement, not precision.

What the two repos contain (read, not run; file references are in the study notes):

- `prism-hologram-ai` does run models, contrary to the brief's lead and to its own README. Its conformance rows describe an integer-only forward pass for Qwen3, Qwen2.5 and Llama, a float audit that refuses any float operation between the admitted bytes and the token ids, and the same bits on a second run. Agreement with the float models is measured, not proved (for Qwen2.5, 54 of 55 positions). No step of a real model is proved in Lean: its own notes say that is out of reach, and that this LexLean proves nothing about a product of two variables.
- `uor-matmul` is an exact integer matrix-multiply library. It has no proofs in the repo: its theorems are cited from an upstream `UorMatMul.lean` that is not included. It uses SHA-256 for its addresses, not BLAKE3, so the stack does not yet have one address function.
- `uor-matmul` uses "Atlas" for the parameter instance (q, T, O) = (4, 3, 8) with 96 classes, the same chain as the explorer. It cites an upstream document, "TF1, Formalization of the Transformer over the UOR Atlas". That document is in none of the five repos studied. It is the place where the thesis is presumably stated, and I have not seen it.
- Neither repo mentions 12288, and neither claims that LLMs are projections of the Atlas.

What integers give:

- Determinism. Float results differ by machine, thread count and library, so the same hidden state has different bits and a different content address on two machines. With integers the hidden state is one fixed object, and its address means something.
- Provable statements. A quantized model is a finite integer function, so exact theorems about it can be stated. Today that reaches toy sizes only.
- A reproducible experiment, checkable bit for bit by anyone.

What integers do not give:

- A verdict. Whether the shared space has Atlas structure is the same question in either arithmetic. Float error is around one part in ten million; the effects measured are tens of percentage points. Rounding is not what stands between the data and the answer.
- A rotation. Plato's Key aligns models with a real orthogonal matrix. The only orthogonal matrices with integer entries are signed permutations (proved here for the 4-dimensional block: exactly 384). So an integer-only projection must do one of two things: approximate the rotation in fixed point with a stated error bound, or restrict to an integer group.
- Scale. Lean cannot evaluate a real model's step, by that repo's own account.

Where the Atlas and integers do fit together. The symmetry group of the E8 lattice acts by integer matrices in a lattice basis. So there is a sharp, finite, integer-only version of the thesis: after one fixed change of frame, the map between any two models is a symmetry of copies of the E8 lattice. This is well-posed and could fail. It still needs the frame to be named in advance.

The next test this suggests, which can run on the models already here: quantize the keys to fixed point, address each key matrix with BLAKE3, and compare the best signed-permutation alignment against the Procrustes rotation. If models aligned by signed permutation in their own neuron basis, an integer-only projection would work as it stands. I expect it to fail, since the models have different widths and no shared neuron basis, and that expectation is recorded here before running it.

## Strongest claim the evidence supports"""
assert a in s
s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
