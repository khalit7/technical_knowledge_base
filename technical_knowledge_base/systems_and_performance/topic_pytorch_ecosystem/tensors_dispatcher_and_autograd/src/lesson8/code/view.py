import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
for t in (grid, grid.t(), grid[1], grid[:, 1], grid[:, 1:]):
    print(tuple(t.shape), t.stride(), t.storage_offset())

begin = grid.data_ptr()
print(grid.t().data_ptr() - begin, grid[:, 1].data_ptr() - begin)
