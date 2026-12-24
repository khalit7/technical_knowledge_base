import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])   # (2, 3)
two = torch.tensor([100., 200.])                          # (2,)
print(grid + two)
