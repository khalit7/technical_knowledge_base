import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
turned = grid.t()
print(turned.clone().stride())
print(turned.contiguous().stride())
print(grid[:, 1:].clone().stride())
