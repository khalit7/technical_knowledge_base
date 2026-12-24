"""Lesson 3. Nobody clears the slopes: backward adds to what is there."""
import numpy as np
import torch
import by_hand
from stage1_tensors import batch, chars
from stage2_autograd import loss_of, train

table = torch.tensor(by_hand.SCORES, requires_grad=True)
x, y = torch.tensor(by_hand.X), torch.tensor(by_hand.Y)
loss_of(table, x, y).backward()
once = table.grad.clone()
print("row 'e' after backward once: ", [round(v, 4) for v in once[0].tolist()])
loss_of(table, x, y).backward()
print("row 'e' after backward twice:", [round(v, 4) for v in table.grad[0].tolist()])
assert torch.allclose(table.grad, 2 * once)

rng, table, losses = np.random.default_rng(0), torch.zeros(len(chars), len(chars), requires_grad=True), []
for step in range(300):
    loss = loss_of(table, *batch(rng))
    loss.backward()
    with torch.no_grad():
        table -= 10 * table.grad             # and no table.grad = None
    losses.append(loss.item())
right = train()[1]
for step in (0, 1, 2, 10, 299):
    print(f'step {step:3d}  loss {losses[step]:7.4f}   with clearing {right[step]:.4f}')
assert abs(losses[1] - right[1]) < 1e-5 and losses[299] > right[299] + 1
