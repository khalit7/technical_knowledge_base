"""Lesson 4. Layers in a plain Python list: no error, and they never learn."""
import torch
import torch.nn as nn
import torch.nn.functional as F
from stage1_tensors import batch, chars
import numpy as np


class Net(nn.Module):
    def __init__(self, keep):
        super().__init__()
        self.table = nn.Embedding(43, 32)
        self.layers = keep([nn.Linear(32, 32), nn.Linear(32, 32)])       # list, or nn.ModuleList
        self.out = nn.Linear(32, 43)

    def forward(self, x, y):
        h = self.table(x)
        for layer in self.layers:
            h = F.relu(layer(h))
        return F.cross_entropy(self.out(h).view(-1, 43), y.view(-1))


for keep in (list, nn.ModuleList):
    torch.manual_seed(0)
    net, rng = Net(keep), np.random.default_rng(0)
    opt, before = torch.optim.AdamW(net.parameters(), lr=0.003), net.layers[0].weight.detach().clone()
    for step in range(300):
        loss = net(*batch(rng))
        loss.backward()
        opt.step()
        opt.zero_grad()
    moved = (net.layers[0].weight - before).abs().max().item()
    print(f'{keep.__name__:10s}  parameters the optimiser sees {sum(p.numel() for p in net.parameters()):5d}   entries in state_dict {len(net.state_dict())}   largest change in layer 0 {moved:.4f}   loss after 300 steps {loss.item():.4f}')
    assert (moved == 0) == (keep is list)


class OnlyAList(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = [nn.Linear(32, 32)]


try:
    torch.optim.AdamW(OnlyAList().parameters())
except ValueError as e:
    print('with nothing but the list:', type(e).__name__ + ':', e)
