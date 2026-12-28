"""Lesson 22, section 4: a learning rate that is a Python number, and one that is a tensor on the card."""
import torch
x = torch.zeros(4096, device='cuda'); slope = torch.ones(4096, device='cuda')


def record(fn):
    g = torch.cuda.CUDAGraph()
    with torch.cuda.graph(g): fn()
    return g


def look(): torch.cuda.synchronize(); return f'{x[5].item():.2f}'


lr = 0.1
g = record(lambda: x.sub_(lr * slope)); g.replay(); a = look(); lr = 0.01; g.replay(); print('Python number |', a, '|', look())
x.zero_(); lr = torch.tensor(0.1, device='cuda')
g = record(lambda: x.sub_(lr * slope)); g.replay(); a = look(); lr.fill_(0.01); g.replay(); print('tensor on the card |', a, '|', look())
