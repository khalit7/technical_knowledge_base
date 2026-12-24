import torch

b = torch.tensor([10., 20.])
a = torch.tensor([1., 2.])
w = torch.tensor([1., 2.], requires_grad=True)     # marked

print(a + b)
print(w + b)
with torch.no_grad():
    print(w + b)
