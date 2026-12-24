"""Stage 0, NumPy only: a table of scores guesses the next character; the slopes are worked out by hand."""
import numpy as np
from ptw import first_page

text = first_page()
chars = sorted(set(text))                                     # 43 different characters
ids = np.array([chars.index(c) for c in text])                # the text as whole numbers, 0 to 42


def batch(rng):
    start = rng.integers(0, len(ids) - 64, size=8)            # 8 windows of 64 characters
    x = np.stack([ids[s:s + 64] for s in start])
    y = np.stack([ids[s + 1:s + 65] for s in start])          # the character that comes next
    return x, y


def loss_and_slope(table, x, y):
    scores = table[x]                                         # look up one row per character: (8, 64, 43)
    p = np.exp(scores - scores.max(-1, keepdims=True))
    p = p / p.sum(-1, keepdims=True)                          # softmax
    right = np.eye(table.shape[1])[y]                         # 1 at the character that came, 0 elsewhere
    loss = -np.log((p * right).sum(-1)).mean()
    slope = np.zeros_like(table)
    np.add.at(slope, x, (p - right) / x.size)                 # every position adds to its character's row
    return loss, slope


def train(steps=300):
    rng = np.random.default_rng(0)
    table = np.zeros((len(chars), len(chars)))                # knows nothing: 1/43 for every character
    losses = []
    for step in range(steps):
        x, y = batch(rng)
        loss, slope = loss_and_slope(table, x, y)
        table -= 10 * slope                                   # one step, step size 10
        losses.append(float(loss))
    return table, losses


if __name__ == '__main__':
    table, losses = train()
    for step in (0, 1, 100, 299):
        print(f'step {step:3d}  loss {losses[step]:.4f}')
