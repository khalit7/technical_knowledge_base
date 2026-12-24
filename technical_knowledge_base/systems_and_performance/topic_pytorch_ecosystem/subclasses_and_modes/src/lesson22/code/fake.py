import torch
from torch._subclasses.fake_tensor import FakeTensorMode

with FakeTensorMode():
    layer = torch.nn.Linear(100_000, 100_000)
    out = layer(torch.ones(3, 100_000))
    print(tuple(out.shape), type(out).__name__)
    print(f"{layer.weight.nbytes:,} bytes, if it were real")
    try:
        out.sum().item()                       # asks for a number
    except Exception as err:
        print(type(err).__name__ + ":", err)
