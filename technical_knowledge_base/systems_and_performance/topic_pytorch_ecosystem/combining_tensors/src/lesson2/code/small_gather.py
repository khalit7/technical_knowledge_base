import torch

three = torch.tensor([[0.1, 0.6, 0.3],
                      [0.4, 0.2, 0.4],
                      [0.375, 0.5, 0.125]])   # (3, 3)
which = torch.tensor([[2], [1], [0]])         # (3, 1)
print(three.gather(1, which))
