# The code printed in the section "Build it". Its real output is out/blocks.json (written by: compute.py blocks); check_numbers.py compares both with the page.
# --- 1
import numpy as np

rng = np.random.default_rng(0)
n = 64                                               # units in every layer
x = rng.normal(size=(500, n))                        # 500 examples, numbers of size about 1

for sd in (0.01, np.sqrt(2 / n), 1.0):               # small, He, large
    h = x
    sizes = []
    for layer in range(20):
        W = rng.normal(size=(n, n)) * sd             # the random start
        h = np.maximum(0, h @ W)                     # weighted sums, then ReLU
        sizes.append(np.sqrt((h ** 2).mean()))       # root of the average square
    print(f"sd {sd:.3f}:", *(f"{sizes[k - 1]:.1e}" for k in (1, 2, 5, 10, 20)))
# --- 2
import torch
from torch import nn
from inbox import make_inbox, split_by_customer      # the course's simulated inbox

box = make_inbox(seed=0)
train, held = split_by_customer(box, seed=0)
clues = torch.tensor(box["X"], dtype=torch.float32)
clues = (clues - clues[train].mean(0)) / clues[train].std(0)
urgent = torch.tensor(box["urgent"], dtype=torch.float32)

class Block(nn.Module):
    def __init__(self, n):
        super().__init__()
        self.norm = nn.LayerNorm(n)
        self.a, self.b = nn.Linear(n, n), nn.Linear(n, n)

    def forward(self, x):
        return x + self.b(torch.relu(self.a(self.norm(x))))       # x + f(x)

def plain(sd):                                       # 20 hidden layers of 64; sd=None: He's rule
    layers = []
    for inputs in [6] + [64] * 19:
        layer = nn.Linear(inputs, 64)
        nn.init.normal_(layer.weight, std=sd or (2 / inputs) ** 0.5)
        nn.init.zeros_(layer.bias)
        layers += [layer, nn.ReLU()]
    return nn.Sequential(*layers, nn.Linear(64, 1))

def blocks():                                        # 10 blocks of two layers, PyTorch's own start
    return nn.Sequential(nn.Linear(6, 64), *[Block(64) for _ in range(10)], nn.LayerNorm(64), nn.Linear(64, 1))

def learn(make, start):
    torch.manual_seed(start)
    model = make()
    loss = lambda rows: nn.functional.binary_cross_entropy_with_logits(model(clues[rows])[:, 0], urgent[rows])
    optimiser = torch.optim.SGD(model.parameters(), lr=0.03)      # plain gradient steps
    for step in range(6):                            # six passes
        for rows in torch.tensor(train)[torch.randperm(len(train))].split(64):
            optimiser.zero_grad()
            loss(rows).backward()
            optimiser.step()
    with torch.no_grad():
        return loss(torch.tensor(held)).item()

for name, make in [("plain, sd 0.01", lambda: plain(0.01)), ("plain, He", lambda: plain(None)), ("x + f(x), LayerNorm", blocks)]:
    print(f"{name:20}", *(f"{learn(make, start):.3f}" for start in range(4)))
# --- 3
norm = nn.BatchNorm1d(1)
norm(torch.tensor([[1.], [7.], [9.], [15.]]))        # one training batch: one unit, four messages
print("averages kept:", norm.running_mean.item(), round(norm.running_var.item(), 3))
print("batch of 2:   ", nn.BatchNorm1d(1)(torch.tensor([[3.], [3.1]])).detach().flatten())
norm.eval()
print("in use:       ", norm(torch.tensor([[9.]])).item())
