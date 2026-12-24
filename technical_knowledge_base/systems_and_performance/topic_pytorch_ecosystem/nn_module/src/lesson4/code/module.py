import torch
import torch.nn as nn
import torch.nn.functional as F

class TableModel(nn.Module):
    def __init__(self, scores):
        super().__init__()                  # an empty list
        self.table = nn.Parameter(scores)   # goes onto the list

    def forward(self, x):                   # input to scores
        return self.table[x]

x = torch.tensor([2, 0, 0, 1, 0, 2, 0, 0])  # now:  s e e h e s e e
y = torch.tensor([0, 0, 1, 0, 2, 0, 0, 2])  # next: e e h e s e e s
scores = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
model = TableModel(scores)
for step in range(2):
    loss = F.cross_entropy(model(x), y)
    print(f"step {step}  loss {loss.item():.4f}")
    loss.backward()
    with torch.no_grad():
        for p in model.parameters():        # the list
            p -= 4 * p.grad
    model.zero_grad()                       # clears
