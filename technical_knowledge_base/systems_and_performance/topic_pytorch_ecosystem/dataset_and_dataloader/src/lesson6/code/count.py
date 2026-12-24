import torch
from torch.utils.data import DataLoader
from windows import Windows

ids = torch.zeros(128_757, dtype=torch.int64)  # as long as our part of the book
data = Windows(ids, 64)
print(len(data))
print(len(DataLoader(data, batch_size=8)))
print(len(DataLoader(data, batch_size=8, drop_last=True)))
