import torch

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
is_e = x == 0
print(is_e)
print(is_e.dtype, is_e.sum())
