import torch
import torch.nn as nn

layer = nn.Linear(4, 2)                       # 4 numbers in, 2 out
layer.weight = nn.Parameter(torch.tensor([[0.624, -1.27, 0.307, 0.052],
                                          [0.0513, 0.1, -0.254, 0.0]]))
layer.bias = nn.Parameter(torch.tensor([0.5, -0.5]))
x = torch.tensor([[1., 2., 3., 4.]])
print(layer(x), layer.weight.nbytes, "bytes")

w = layer.weight.detach()
scale = w.abs().amax(dim=1) / 127     # the largest size in each row / 127
small = (w / scale[:, None]).round().to(torch.int8)  # each row by its own
print(small, small.nbytes, "bytes")

layer.weight = nn.Parameter(small, requires_grad=False)
try:
    layer(x)
except RuntimeError as err:
    print("RuntimeError:", err)
