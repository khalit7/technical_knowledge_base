import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
row = grid[0]
row[1] = 0
print(grid)
