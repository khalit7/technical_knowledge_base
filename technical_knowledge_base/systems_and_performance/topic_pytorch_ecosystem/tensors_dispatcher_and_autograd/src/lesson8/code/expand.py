import torch

col = torch.tensor([[100.], [200.]])        # shape (2, 1)
wide = col.expand(2, 3)                     # stretched to (2, 3)
print(wide)
print(wide.stride())
print(wide.numel(), "elements,", wide.untyped_storage().nbytes(), "bytes")
