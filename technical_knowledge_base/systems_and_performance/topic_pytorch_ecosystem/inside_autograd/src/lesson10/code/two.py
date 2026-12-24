import torch
from hand import x, y, new_table

table = new_table()
table.requires_grad = True
logs = -table.log_softmax(dim=-1)       # -ln of all probabilities
loss_0 = logs[x[0], y[0]].sum() / 8     # window 0
loss_1 = logs[x[1], y[1]].sum() / 8     # window 1

loss_0.backward(retain_graph=True)      # keep the numbers: once more
print(table.grad[0])
loss_1.backward()
print(table.grad[0])
