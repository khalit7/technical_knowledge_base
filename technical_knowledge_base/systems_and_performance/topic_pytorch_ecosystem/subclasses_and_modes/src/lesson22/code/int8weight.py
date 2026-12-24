import torch
import torch.nn as nn

aten = torch.ops.aten


class Int8Weight(torch.Tensor):
    """Looks like a float32 table; holds 8-bit numbers and a scale a row."""

    @staticmethod
    def __new__(cls, small, scale, turned=False):
        shape = small.shape[::-1] if turned else small.shape
        return torch.Tensor._make_wrapper_subclass(cls, shape, dtype=scale.dtype)

    def __init__(self, small, scale, turned=False):
        self.small, self.scale, self.turned = small, scale, turned

    @classmethod
    def from_float(cls, w):
        scale = w.abs().amax(dim=1).clamp(min=1e-8) / 127     # not 0,
        # even for a row of zeros; [:, None] makes a column of the scales
        return cls((w / scale[:, None]).round().to(torch.int8), scale)

    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
        if func is aten.detach.default:                   # nn.Parameter asks
            w = args[0]
            return cls(w.small, w.scale, w.turned)
        if func is aten.t.default:                        # turn: a new sign
            w = args[0]
            return cls(w.small, w.scale, not w.turned)
        if func is aten.addmm.default and not kwargs:     # forward
            bias, x, w = args
            if isinstance(w, cls) and w.turned:
                return bias + (x @ w.small.float().t()) * w.scale
        if func is aten.mm.default:                       # the way back, to x
            slope, w = args
            if isinstance(w, cls) and not w.turned:
                return (slope * w.scale) @ w.small.float()
        if func is aten.linear.default:                   # inference_mode
            return func.decompose(*args)                  # as t and addmm
        raise NotImplementedError(f"Int8Weight has no code for {func}")


def to_int8(layer):                                       # changes this Linear
    w = Int8Weight.from_float(layer.weight.detach())
    layer.weight = nn.Parameter(w, requires_grad=False)
