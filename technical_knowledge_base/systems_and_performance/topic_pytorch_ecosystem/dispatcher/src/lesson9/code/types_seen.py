import numpy as np
import torch
from torch.utils._python_dispatch import TorchDispatchMode


class ShowTypes(TorchDispatchMode):
    def __torch_dispatch__(self, func, types, args=(), kwargs=None):
        result = func(*args, **(kwargs or {}))
        several = isinstance(result, (tuple, list))  # as split gives
        for t in result if several else [result]:
            if torch.is_tensor(t):
                print(f"{str(func):22}", t.dtype)
        return result


x = torch.ones(4, 3)
scale = torch.from_numpy(np.array([0.5, 1.0, 2.0]))  # from elsewhere

with ShowTypes():
    h = torch.relu(x + 1)
    h = h * scale
    out = h.sum()
