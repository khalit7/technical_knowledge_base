"""Toy check for sections 2 and 4: what one AdamW step does, full fine-tuning against LoRA.

One 512 x 512 linear layer, a regression target, unit-normal inputs, loss L = half the mean squared error.
AdamW's first step moves every trained number by eta times the sign of its gradient. Full: a step on W.
LoRA: A random (uniform +-1/sqrt(512), as PEFT's Kaiming init), B = 0, so only B moves; alpha = 16, scale alpha/r
(the LoRA paper) or alpha/sqrt(r) (rsLoRA). For each, averaged over 20 draws of A:
  drop: the first-order loss drop, -<gradient, change of W>: the useful part of the step;
  move: the size of the change of the output on 256 inputs: the total movement, useful and side parts together.
Writes out/adam_rank.json. CPU, a few seconds. Run: python3 adam_rank.py"""
import json, os
import numpy as np

rng = np.random.default_rng(1)
d, T, eta = 512, 4096, 1e-3
X = rng.standard_normal((T, d))
Wt = rng.standard_normal((d, d)) / np.sqrt(d) * 0.1      # the change the job wants
G = -(X @ Wt.T).T @ X / T                                 # dL/dW at W's starting point
xt = X[:256]
dWf = -eta * np.sign(G)
out = {"full": {"drop": float(-(G * dWf).sum()), "move": float(np.linalg.norm(xt @ dWf.T))}}
for name, sc in (("alpha_r", lambda r: 16 / r), ("alpha_sqrt_r", lambda r: 16 / np.sqrt(r))):
    out[name] = {}
    for r in (1, 4, 16, 64):
        drops, moves = [], []
        for _ in range(20):
            A = rng.uniform(-1, 1, (r, d)) / np.sqrt(d)
            dW = sc(r) * (-eta * np.sign(G @ A.T)) @ A
            drops.append(-(G * dW).sum()); moves.append(np.linalg.norm(xt @ dW.T))
        out[name][str(r)] = {"drop": float(np.mean(drops)), "move": float(np.mean(moves))}
for k, v in out.items():
    print(k, v)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "adam_rank.json"), "w"), indent=1)
