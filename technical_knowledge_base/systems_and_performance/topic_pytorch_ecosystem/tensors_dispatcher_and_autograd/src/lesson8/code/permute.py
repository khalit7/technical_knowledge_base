import torch

scores = torch.zeros(2, 4, 3)
print(scores.stride())
print(scores.permute(0, 2, 1).stride())
print(scores.transpose(1, 2).stride())   # the same swap
print(scores.unsqueeze(0).stride())
