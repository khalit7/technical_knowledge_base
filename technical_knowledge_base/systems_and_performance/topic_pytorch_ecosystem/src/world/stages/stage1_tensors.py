"""Stage 1 adds tensors: the same lines with PyTorch instead of NumPy; the slopes are still worked out by hand."""
import numpy as np
import torch
from ptw import first_page

text = first_page()
chars = sorted(set(text))
ids = torch.tensor([chars.index(c) for c in text])


def batch(rng):
    start = rng.integers(0, len(ids) - 64, size=8)            # the same random starts as stage 0
    x = torch.stack([ids[s:s + 64] for s in start])
    y = torch.stack([ids[s + 1:s + 65] for s in start])
    return x, y


def loss_and_slope(table, x, y):
    scores = table[x]                                         # (8, 64, 43)
    p = torch.softmax(scores, dim=-1)
    right = torch.eye(table.shape[1], dtype=table.dtype)[y]
    loss = -(p * right).sum(-1).log().mean()
    slope = torch.zeros_like(table)
    slope.index_put_((x,), (p - right) / x.numel(), accumulate=True)
    return loss, slope


def train(steps=300):
    rng = np.random.default_rng(0)
    table = torch.zeros(len(chars), len(chars))
    losses = []
    for step in range(steps):
        x, y = batch(rng)
        loss, slope = loss_and_slope(table, x, y)
        table -= 10 * slope
        losses.append(loss.item())
    return table, losses


if __name__ == '__main__':
    table, losses = train()
    for step in (0, 1, 100, 299):
        print(f'step {step:3d}  loss {losses[step]:.4f}')
