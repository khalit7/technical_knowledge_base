import torch
import torch.nn.functional as F
from hand import new_table

text = torch.tensor([2, 0, 0, 1, 0, 2, 0, 0, 2])  # seehesees
table = new_table()
table.requires_grad = True
fade = torch.tensor(0.5, requires_grad=True)        # learned too
state = torch.zeros(3)                          # the memory

for step in range(8):
    state = fade * state + table[text[step]]   # faded old + new
    loss = F.cross_entropy(state, text[step + 1])
    print(step, f"{loss.item():.4f}")
    loss.backward()
    with torch.no_grad():
        table -= table.grad
        fade -= 0.1 * fade.grad
    table.grad = None
    fade.grad = None
