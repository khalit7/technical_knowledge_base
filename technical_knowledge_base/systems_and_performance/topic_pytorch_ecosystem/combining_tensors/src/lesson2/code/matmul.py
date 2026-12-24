import torch

A = torch.tensor([[1., 2., 0.],
                  [0., 1., 3.]])              # (2, 3): 2 places
W = torch.tensor([[1., 0., 2., 1.],
                  [0., 1., 1., 2.],
                  [2., 1., 0., 0.]])      # (3, 4)
print(A @ W)                         # (2, 4)
