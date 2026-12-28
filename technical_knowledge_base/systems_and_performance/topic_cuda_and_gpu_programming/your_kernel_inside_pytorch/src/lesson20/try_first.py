import torch
from torch.utils.cpp_extension import load

load("first", ["first.cu"], is_python_module=False)

x = torch.arange(1000.0, device="cuda")
y = torch.ops.first.square(x)
print("square is back")
right = x * x
print(y[:4], right[:4])
