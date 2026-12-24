import torch
import torch.nn as nn
from int8weight import to_int8

layer = nn.Linear(4, 2)
layer.weight = nn.Parameter(torch.tensor([[0.624, -1.27, 0.307, 0.052],
                                          [0.0513, 0.1, -0.254, 0.0]]))
layer.bias = nn.Parameter(torch.tensor([0.5, -0.5]))
x = torch.tensor([[1., 2., 3., 4.]], requires_grad=True)

for kind in ("float32", "8 bits"):
    out = layer(x)
    slope = torch.autograd.grad(out.sum(), x)[0]
    print(kind, out.detach(), "slopes of x", slope)
    if kind == "float32":
        to_int8(layer)
print(type(layer.weight).__name__,
      isinstance(layer.weight, nn.Parameter))
