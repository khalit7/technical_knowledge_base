import torch

x = torch.tensor([3., 5.], requires_grad=True)

composed = x * x                               # PyTorch's own operator
print(composed)

try:
    x.numpy() ** 2                             # another library
except RuntimeError as err:
    print("RuntimeError:", err)

outside = torch.from_numpy(x.detach().numpy() ** 2)
print(outside, outside.requires_grad)
