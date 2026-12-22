# The code printed in the section "Build it". Its real output is out/blocks.json; check_numbers.py compares both with the page.
# --- 1
import numpy as np

clues = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])   # one row per case: regular, long wait
W1 = np.array([[-1, 1],                              # unit 1: long - regular
               [1, -1]])                             # unit 2: regular - long
W2, base = np.array([2, 2]), -1

sums = clues @ W1.T                                  # .T turns W1, because here each case is a row; one column per unit
h = np.maximum(0, sums)                              # the bend
print("hidden layer\n", h)
print("scores          ", h @ W2 + base)
print("without the bend", sums @ W2 + base)
# --- 2
import torch
from torch import nn

x = torch.tensor(clues, dtype=torch.float32)
y = torch.tensor([0., 1., 1., 0.])                   # urgent: new and long, regular and short

def learn(units, start):
    torch.manual_seed(start)
    model = nn.Sequential(nn.Linear(2, units), nn.ReLU(), nn.Linear(units, 1))
    for table in (model[0], model[2]):               # start: random weights, bases 0
        nn.init.normal_(table.weight)
        nn.init.zeros_(table.bias)
    optimiser = torch.optim.Adam(model.parameters(), lr=0.03)
    for step in range(1500):
        loss = nn.functional.binary_cross_entropy_with_logits(model(x)[:, 0], y)
        optimiser.zero_grad()
        loss.backward()
        optimiser.step()
    return model, loss.item()

for units in (2, 8):
    losses = [learn(units, start)[1] for start in range(20)]
    print(units, "units, starts 0 to 9:", *(f"{l:.3f}" for l in losses[:10]))
    print("  all four cases right:", sum(l < 0.01 for l in losses), "of 20 starts")
# --- 3
def never_on(model, inputs):
    """How many hidden units are 0 for every one of these inputs?"""
    h = model[1](model[0](inputs))                   # after the ReLU
    return (h == 0).all(dim=0).sum().item()

for start in range(5):
    model, loss = learn(2, start)
    print(f"start {start}: loss {loss:.3f}, units never on: {never_on(model, x)} of 2")
# --- 4
class SwiGLU(nn.Module):
    def __init__(self, d, hidden):
        super().__init__()
        self.gate = nn.Linear(d, hidden, bias=False)
        self.value = nn.Linear(d, hidden, bias=False)
        self.down = nn.Linear(hidden, d, bias=False)

    def forward(self, x):
        return self.down(nn.functional.silu(self.gate(x)) * self.value(x))

count = lambda m: sum(p.numel() for p in m.parameters())
d = 768
plain = nn.Sequential(nn.Linear(d, 4 * d, bias=False), nn.GELU(), nn.Linear(4 * d, d, bias=False))
print("plain, 4 d wide     ", f"{count(plain):,}")
print("SwiGLU, 4 d wide    ", f"{count(SwiGLU(d, 4 * d)):,}")
print("SwiGLU, 8 d / 3 wide", f"{count(SwiGLU(d, 8 * d // 3)):,}")
