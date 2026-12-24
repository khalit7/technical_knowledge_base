import torch
from hand import new_table

table = new_table()
table.requires_grad = True
part = table.exp()
row = part[0]                   # 1, 6, 3: the row of 'e'
row /= row.sum()                # now 0.1, 0.6, 0.3
loss = -row[1].log()            # 'h' came
print(f"loss {loss.item():.4f}")
loss.backward()
