import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
turned = grid.t()
print(grid.is_contiguous(), turned.is_contiguous())

flat = grid.reshape(6)
print(flat, flat.data_ptr() == grid.data_ptr())
flat = turned.reshape(6)
print(flat, flat.data_ptr() == grid.data_ptr())
