import warnings

import torch
from build import load_mine

load_mine("mine", "mine.cu")                  # without mine.py: no rule
scores = torch.randn(1, 64, 64, device="cuda", requires_grad=True)
weight = torch.ones(1, device="cuda", requires_grad=True)

with warnings.catch_warnings(record=True) as seen:
    warnings.simplefilter("always")
    p = torch.ops.mine.softmax(scores, 0.125)
    (p * weight).sum().backward()
print("scores.grad", scores.grad)
print("weight.grad", weight.grad)
print("warning:", str(seen[0].message).split(". ")[0])
