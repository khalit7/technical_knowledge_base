"""The pattern of the wrong rounds: the opening's loop, 1,000 rounds, with 0, 1, 2 or 4 more fills in the side stream in every round. The period is fitted by phase: a period that ends in a right round only leaves a gap, which would fool a mean distance."""
import cmath
import math
import torch
from build import load_mine
load_mine('first', 'first.cu'); square = torch.ops.first.square; side = torch.cuda.Stream(); z = torch.zeros(16, device='cuda')
def fit(w):                                     # the period for which the wrong rounds share a phase best: (agreement, period)
    return max((abs(sum(cmath.exp(2j * math.pi * k / (p / 200)) for k in w)) / len(w), p / 200) for p in range(500, 8000))
for extra in (0, 1, 2, 4):
    x = torch.zeros(1000, device='cuda'); w = []; counts = []
    with torch.cuda.stream(side):
        for k in range(1, 1001):
            for _ in range(extra): z.fill_(1)
            x.fill_(k); y = square(x); torch.cuda.synchronize(); bad = int((y.cpu() != k * k).sum())
            if bad: w.append(k); counts.append(bad)
    a, p = fit(w); print(f'{extra} more fills: {len(w)} of 1000 rounds wrong, fitted period {p:.2f} (agreement {a:.2f}), wrong numbers in a round {sorted(set(counts))}', flush=True)
