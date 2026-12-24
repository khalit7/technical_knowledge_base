import torch

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])   # seeh, esee
table = torch.tensor([[0, 2, 1],                 # the opening's
                      [1, 0, 1],
                      [2, 3, 0]])
scores = table[x]

print(x.shape, x.ndim, x.numel())
print(scores.shape, scores.ndim, scores.numel())
