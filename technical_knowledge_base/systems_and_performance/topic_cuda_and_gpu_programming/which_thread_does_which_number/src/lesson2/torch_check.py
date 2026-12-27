# Sections 4, 5 and 7: the same in PyTorch, on the card. usage: python torch_check.py
import torch
x = torch.arange(64 * 43, dtype=torch.float32, device="cuda").view(64, 43)
bias = 1000 * torch.arange(1, 44, device="cuda")
y = x + bias
# which tensors lie row after row? strides of a table of 64 x 43
print(x.stride(), x.t().stride(), (x.t() + 1).stride(), (x.t() + 1).contiguous().stride())
print(x[3, 5].item(), y[1, 0].item())

z = torch.arange(8 * 64 * 43).view(8, 64, 43)
print(z[2, 10, 5].item(), z.stride())
