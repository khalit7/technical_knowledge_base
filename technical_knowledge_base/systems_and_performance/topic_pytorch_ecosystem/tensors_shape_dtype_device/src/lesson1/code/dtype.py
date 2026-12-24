import torch

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
scores = torch.zeros(2, 4, 3)
print(x.dtype, x.element_size(), x.nbytes)
print(scores.dtype, scores.element_size(), scores.nbytes)
