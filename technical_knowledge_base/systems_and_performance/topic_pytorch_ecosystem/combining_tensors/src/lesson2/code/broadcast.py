import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])   # (2, 3)
row = torch.tensor([1., 2., 3.])                          # (3,)
column = torch.tensor([[100.], [200.]])                   # (2, 1)

print(grid + row)
print(grid + column)
