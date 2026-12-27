# Section 9: the same square in PyTorch, and the address inside a tensor
import torch

x = torch.arange(1000, device="cuda") * 0.5
y = x * x
print(y[5].item())
print(hex(x.data_ptr()))
print(hex(x[5:].data_ptr()))
print(x[5:].data_ptr() - x.data_ptr())
