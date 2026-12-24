import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
scores = torch.zeros(2, 4, 3)    # 2 windows, 4 places, 3 scores
print(grid.stride())
print(scores.stride())
