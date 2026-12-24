import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
print(grid.sum(dim=0))
print(grid.sum(dim=1))
print(grid.sum())
print(grid.sum(dim=1, keepdim=True))
