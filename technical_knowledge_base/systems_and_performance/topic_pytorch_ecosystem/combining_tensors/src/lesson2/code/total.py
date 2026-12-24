import torch

loss = torch.ones(8, 8)   # stretched by mistake, and no mean
total = 0.0
total += loss
print(total.shape)
