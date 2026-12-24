import torch
import torch.nn as nn

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])  # seeh, esee
table = nn.Embedding(43, 32)            # 43 rows of 32 numbers
h = table(x)
print(h.shape)
print(torch.equal(h, table.weight[x]))  # by hand
