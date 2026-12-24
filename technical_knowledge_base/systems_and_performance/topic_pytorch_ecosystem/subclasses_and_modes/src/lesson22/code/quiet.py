import torch
import torch.nn as nn
from torch.utils._pytree import tree_map  # see below
from int8weight import Int8Weight


class Quiet(Int8Weight):                   # do not copy this
    @classmethod
    def __torch_dispatch__(cls, func, types, args=(), kwargs=None):
        try:
            return super().__torch_dispatch__(func, types, args, kwargs)
        except NotImplementedError:        # unknown: go float32
            def as_float(t):
                if not isinstance(t, cls):
                    return t
                return t.small.float() * t.scale[:, None]
            return func(*tree_map(as_float, args),
                        **tree_map(as_float, kwargs or {}))


for kind in (Quiet, Int8Weight):
    torch.manual_seed(0)
    layer = nn.Linear(4, 2)
    w = kind.from_float(layer.weight.detach())
    layer.weight = nn.Parameter(w)         # marked
    optimiser = torch.optim.SGD(layer.parameters(), lr=0.1)
    before = layer.weight.small.clone()
    print(kind.__name__)
    try:
        for step in range(3):
            loss = (layer(torch.ones(1, 4)) - 1).square().sum()
            optimiser.zero_grad()
            loss.backward()
            optimiser.step()
            print(f"  loss {loss.item():.4f}, weight moved:",
                  not torch.equal(before, layer.weight.small))
    except NotImplementedError as err:
        print("  NotImplementedError:", err)
