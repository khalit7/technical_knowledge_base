import torch
import torch.nn as nn
import torch.nn.functional as F
from gpt import Block, small_start
from book import ids, val_ids

V = 65


class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.tok = nn.Embedding(V, 256)
        self.pos = nn.Embedding(64, 256)
        self.blocks = [Block(256, 4) for _ in range(4)]
        self.ln_f = nn.LayerNorm(256)
        self.head = nn.Linear(256, V, bias=False)
        self.apply(small_start)

    def forward(self, x):
        h = self.tok(x) + self.pos(torch.arange(x.shape[1]))
        for block in self.blocks:
            h = block(h)
        return self.head(self.ln_f(h)).softmax(dim=-1)


torch.manual_seed(0)
gen = torch.Generator().manual_seed(0)
model = Model()
optimiser = torch.optim.AdamW(model.parameters(), lr=6e-4)
for step in range(300):
    start = torch.randint(len(ids) - 64, (8,), generator=gen)
    at = start[:, None] + torch.arange(64)
    x, y = ids[at], ids[at + 1]
    loss = F.cross_entropy(model(x).reshape(-1, V), y.reshape(-1))
    loss.backward()
    optimiser.step()
n = (len(val_ids) - 1) // 64 * 64
x, y = val_ids[:n].view(-1, 64), val_ids[1:n + 1].view(-1, 64)
with torch.no_grad():
    loss = F.cross_entropy(model(x).reshape(-1, V), y.reshape(-1))
print(f"validation {loss.item():.4f}")
