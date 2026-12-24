import torch

def same_storage(p, q):
    return p.untyped_storage().data_ptr() == q.untyped_storage().data_ptr()

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
print(same_storage(grid, grid[0:2]))
print(same_storage(grid, grid[[0, 1]]))
print(same_storage(grid[0], grid[1]))
