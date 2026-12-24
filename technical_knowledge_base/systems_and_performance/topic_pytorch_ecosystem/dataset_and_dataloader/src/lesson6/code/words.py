import torch
from torch.utils.data import DataLoader

number = {"e": 0, "h": 1, "s": 2}
words = [torch.tensor([number[c] for c in w]) for w in ("see", "he", "sees")]
pairs = [(w[:-1], w[1:]) for w in words]       # now, next
for x, y in DataLoader(pairs, batch_size=3):
    print(x)
