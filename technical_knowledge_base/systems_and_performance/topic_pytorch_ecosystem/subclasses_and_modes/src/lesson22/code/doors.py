import torch
import torch.nn.functional as F
from torch.overrides import TorchFunctionMode
from torch.utils._python_dispatch import TorchDispatchMode


class Upper(TorchFunctionMode):
    def __torch_function__(self, func, types, args=(), kwargs=None):
        print("upper:", func.__name__)
        return func(*args, **(kwargs or {}))


class Lower(TorchDispatchMode):
    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        print("         lower:", func)
        return func(*args, **(kwargs or {}))


x = torch.ones(1, 4, requires_grad=True)
weight, bias = torch.ones(2, 4), torch.ones(2)
slopes = torch.ones(1, 2)   # both outputs count once

with Upper(), Lower():
    out = F.linear(x, weight, bias)
    print("-- and back --")
    out.backward(slopes)
