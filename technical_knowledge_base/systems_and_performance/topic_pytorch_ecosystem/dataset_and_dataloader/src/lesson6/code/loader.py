import torch
from torch.utils.data import DataLoader
from windows import data

torch.manual_seed(0)
loader = DataLoader(data, batch_size=2, shuffle=True)
for epoch in range(2):
    print("epoch", epoch)
    for x, y in loader:
        print(x.tolist(), tuple(x.shape))
