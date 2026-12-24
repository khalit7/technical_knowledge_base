import torch
from hand import x, y, new_table

table = new_table()
table.requires_grad = True

part = table.exp()
total = part.sum(dim=-1, keepdim=True)
total += 1e-9                  # in place: never divide by 0
part /= total                  # in place: now probabilities
loss = -part[x, y].log().mean()

print(f"loss {loss.item():.4f}")
loss.backward()
print(table.grad[0])
