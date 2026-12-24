"""Stage 2 adds autograd: write only the loss; backward() works out the slopes."""
import numpy as np
import torch
import torch.nn.functional as F
from stage1_tensors import batch, chars


def loss_of(table, x, y):
    scores = table[x]
    return F.cross_entropy(scores.view(-1, scores.shape[-1]), y.view(-1))     # softmax, then the mean loss


def train(steps=300):
    rng = np.random.default_rng(0)
    table = torch.zeros(len(chars), len(chars), requires_grad=True)
    losses = []
    for step in range(steps):
        x, y = batch(rng)
        loss = loss_of(table, x, y)
        loss.backward()                                       # adds the slopes to table.grad
        with torch.no_grad():
            table -= 10 * table.grad
        table.grad = None                                     # clear them for the next step
        losses.append(loss.item())
    return table, losses


if __name__ == '__main__':
    table, losses = train()
    for step in (0, 1, 100, 299):
        print(f'step {step:3d}  loss {losses[step]:.4f}')
