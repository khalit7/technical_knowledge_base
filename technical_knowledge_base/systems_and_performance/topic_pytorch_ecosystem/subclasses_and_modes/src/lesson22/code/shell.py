import torch
import torch.nn as nn


class Shell(torch.Tensor):
    @staticmethod
    def __new__(cls, small, scale):
        return torch.Tensor._make_wrapper_subclass(
            cls, small.shape, dtype=scale.dtype)   # says: float32

    def __init__(self, small, scale):
        self.small, self.scale = small, scale      # the real numbers

    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
        raise NotImplementedError(f"Shell has no code for {func}")


small = torch.tensor([[62, -127, 31, 5], [26, 50, -127, 0]],
                     dtype=torch.int8)
w = Shell(small, torch.tensor([0.01, 0.002]))
print("outside:", tuple(w.shape), w.dtype)
print("inside: ", w.small.nbytes, "+", w.scale.nbytes, "bytes")
print(torch._C._dispatch_keys(w))
try:
    nn.Parameter(w, requires_grad=False)
except NotImplementedError as err:
    print("NotImplementedError:", err)
