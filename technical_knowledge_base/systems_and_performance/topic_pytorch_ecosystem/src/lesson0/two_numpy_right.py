import numpy as np
from batches import batch, small_random

table = np.zeros((43, 43))
second = small_random()
every = np.arange(512)
for step in range(300):
    x, y = batch()
    # forward: from the characters to the loss
    scores = table[x] @ second
    p = np.exp(scores)
    p = p / p.sum(axis=1, keepdims=True)  # per row
    loss = -np.log(p[every, y]).mean()
    # slopes, worked out by hand
    error = p.copy()
    error[every, y] -= 1
    slope = np.zeros((43, 43))
    np.add.at(slope, x, error / 512 @ second.T)          # changed: back through the second table
    slope_second = table[x].T @ (error / 512)            # new
    # the update
    table -= 10 * slope
    second -= 10 * slope_second                          # new
    if step in (0, 1, 100, 299):
        print(f"step {step:3d}  loss {loss:.4f}")
