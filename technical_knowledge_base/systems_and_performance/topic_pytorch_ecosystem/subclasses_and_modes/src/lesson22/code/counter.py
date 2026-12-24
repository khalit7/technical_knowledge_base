import torch
from torch.utils._python_dispatch import TorchDispatchMode

aten = torch.ops.aten


class Multiplications(TorchDispatchMode):
    def __init__(self):
        super().__init__()
        self.total = 0
        self.unknown = set()              # what we did not count

    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        if func in (aten.mm.default, aten.addmm.default):
            left, right = args[-2:]         # (n, k) times (k, m)
            n, k = left.shape
            self.total += n * k * right.shape[1]
        else:
            self.unknown.add(str(func))
        return func(*args, **(kwargs or {}))
