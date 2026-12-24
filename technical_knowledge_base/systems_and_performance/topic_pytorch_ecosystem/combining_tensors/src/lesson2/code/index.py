import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])

print(grid[1, 2])          # one element
print(grid[1])             # row 1
print(grid[:, 1])          # column 1
print(grid[:, 1:2])        # column 1 again, as a slice
print(grid[grid > 25])     # with a mask
