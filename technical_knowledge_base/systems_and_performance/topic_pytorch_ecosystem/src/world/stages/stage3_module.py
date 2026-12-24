"""Stage 3 adds nn.Module: the model is an object that knows its own parameters."""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from stage1_tensors import batch, chars


class TableModel(nn.Module):
    def __init__(self, vocab_size):
        super().__init__()
        self.table = nn.Parameter(torch.zeros(vocab_size, vocab_size))

    def forward(self, x, y):
        scores = self.table[x]
        return scores, F.cross_entropy(scores.view(-1, scores.shape[-1]), y.view(-1))


def train(steps=300):
    rng = np.random.default_rng(0)
    model = TableModel(len(chars))
    losses = []
    for step in range(steps):
        x, y = batch(rng)
        scores, loss = model(x, y)
        loss.backward()
        with torch.no_grad():
            for p in model.parameters():                      # works for any model, not only this one
                p -= 10 * p.grad
        model.zero_grad()
        losses.append(loss.item())
    return model, losses


if __name__ == '__main__':
    model, losses = train()
    for step in (0, 1, 100, 299):
        print(f'step {step:3d}  loss {losses[step]:.4f}')
