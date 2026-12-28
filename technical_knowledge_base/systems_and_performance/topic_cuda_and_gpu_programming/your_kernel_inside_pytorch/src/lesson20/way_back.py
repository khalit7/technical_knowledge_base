import math
import torch
import mine

torch.manual_seed(0)
later = torch.ones(64, 64, dtype=torch.bool, device="cuda").triu(1)
most = {"ours": 0, "the sum forgotten": 1e9, "the factor forgotten": 1e9}

for _ in range(100):                                   # 100 batches of tables
    x = (torch.randn(8, 4, 64, 64, device="cuda") * 20).requires_grad_()
    g = torch.randn_like(x)                            # any slopes may arrive

    p = mine.softmax(x, 0.125)
    ours, = torch.autograd.grad(p, x, g)

    x64 = x.detach().double().requires_grad_()         # the same in 64 bits
    p64 = (x64 * 0.125).masked_fill(later, -math.inf).softmax(-1)
    right, = torch.autograd.grad(p64, x64, g.double())

    far = lambda t: (t - right).abs().max().item()     # the largest difference
    most["ours"] = max(most["ours"], far(ours))
    s = (g * p).sum(-1, keepdim=True)
    for name, wrong in [("the sum forgotten", p * g * 0.125),
                        ("the factor forgotten", p * (g - s))]:
        most[name] = min(most[name], far(wrong))

for name, value in most.items():
    print(f"{name:21s} {value:.1e}")
