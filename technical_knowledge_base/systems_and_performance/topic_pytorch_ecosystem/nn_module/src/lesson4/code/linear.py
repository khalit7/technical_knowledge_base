import torch
import torch.nn as nn

layer = nn.Linear(3, 2)                 # 3 in, 2 out
with torch.no_grad():                   # our own numbers
    layer.weight.copy_(torch.tensor([[1., 0., 2.], [1., -1., 1.]]))
    layer.bias.copy_(torch.tensor([10., 20.]))

h = torch.tensor([1., 2., 3.])
print(layer(h))
print(h @ layer.weight.T + layer.bias)  # the same by hand
print(layer.weight.shape, layer.bias.shape)

rows = torch.tensor([[1., 2., 3.], [0., 1., 1.]])
print(layer(rows))                      # two rows at once
