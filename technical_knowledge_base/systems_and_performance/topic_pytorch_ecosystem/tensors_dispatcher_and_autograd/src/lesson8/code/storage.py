import torch

grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
memory = grid.untyped_storage()
print(memory.nbytes())
print(list(memory)[:8])          # the first 8 of the 24 bytes
