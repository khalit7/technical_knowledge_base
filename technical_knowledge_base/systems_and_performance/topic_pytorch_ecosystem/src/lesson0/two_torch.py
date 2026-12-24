import torch
import torch.nn.functional as F
from batches import batch, small_random

table = torch.zeros(43, 43, requires_grad=True)
second = torch.tensor(small_random(), requires_grad=True)
for step in range(300):
    x, y = [torch.from_numpy(a) for a in batch()]
    # forward: from the characters to the loss
    scores = table[x] @ second
    loss = F.cross_entropy(scores, y)
    # slopes
    loss.backward()
    # the update
    with torch.no_grad():
        table -= 10 * table.grad
        second -= 10 * second.grad
    table.grad = None
    second.grad = None
    if step in (0, 1, 100, 299):
        print(f"step {step:3d}  loss {loss.item():.4f}")
