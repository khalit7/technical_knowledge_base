import torch
import torch.nn.functional as F
from hand import x, y, new_table

table = new_table()
table.requires_grad = True
second = torch.eye(3, requires_grad=True)   # changes nothing yet

rows = table[x].detach()                    # "only the numbers"
scores = rows @ second
loss = F.cross_entropy(scores.reshape(8, 3), y.reshape(8))
loss.backward()

print(f"loss {loss.item():.4f}")
print("table ", table.grad)
print("second", second.grad)
print("needs slopes:", table.requires_grad, rows.requires_grad,
      scores.requires_grad, loss.requires_grad)
