import torch

print(torch.zeros(2, 3))
print(torch.arange(4))
gen = torch.Generator().manual_seed(0)
print(torch.randn(2, 3, generator=gen))
