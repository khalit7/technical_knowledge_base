import torch
from int8weight import to_int8
from torch.utils._python_dispatch import TorchDispatchMode


class Watch(TorchDispatchMode):      # lesson 9's, printing
    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        print(func, [type(a).__name__ for a in args])
        return func(*args, **(kwargs or {}))


layer = torch.nn.Linear(4, 2)
to_int8(layer)
x = torch.ones(1, 4)
with Watch():
    layer(x)
