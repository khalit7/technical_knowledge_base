"""The three mistakes of shop.cu and shop.py, each shown by a run."""
import torch
from shop import scale
x = torch.arange(8.0, device="cuda").view(2, 4)
print("part of a table right:", torch.equal(scale(x[:, 1:], .5), x[:, 1:] * .5))
s = x.clone().requires_grad_(); scale(s, .5).sum().backward(); print("slope", s.grad[0, 0].item(), "right: 0.5")
side = torch.cuda.Stream(); z = torch.zeros(1000, device="cuda"); w = torch.ones(1024, 1024, device="cuda"); bad = 0
with torch.cuda.stream(side):
    for k in range(1, 101): w @ w; z.fill_(k); bad += bool((scale(z, .5) != k * .5).any()); torch.cuda.synchronize()
print("behind a matmul in another stream, wrong rounds:", bad, "of 100")
