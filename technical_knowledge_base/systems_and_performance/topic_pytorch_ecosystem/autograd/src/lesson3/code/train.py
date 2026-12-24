import torch
import torch.nn.functional as F
from batches import batch                  # lesson 0's file

table = torch.zeros(43, 43, requires_grad=True)
for step in range(300):
    x, y = [torch.from_numpy(a) for a in batch()]
    loss = F.cross_entropy(table[x], y)    # softmax, -ln, mean
    loss.backward()
    with torch.no_grad():
        table -= 10 * table.grad
    table.grad = None                      # only script A has this line
    if step in (0, 1, 2, 10, 299):
        print(f"step {step:3d}  loss {loss.item():.4f}")
