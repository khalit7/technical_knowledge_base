import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
print(grid.reshape(3, 2))
print(grid.permute(1, 0))
