import torch

guess = torch.arange(1., 9.)                 # 1, 2, ... 8
truth = torch.arange(1., 9.).view(8, 1)      # the same numbers, as a column
print(((guess - truth) ** 2).mean().item())
