import torch
import torch.nn as nn

x = torch.tensor([1., 2.])
layer = nn.Linear(2, 1)
x.to(torch.float64)                             # the result is thrown away
layer.to(torch.float64)                         # so is this one
print(x.dtype)
print(layer.weight.dtype)
