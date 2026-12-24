import torch

losses = torch.tensor([0.9808, 2.3026, 0.5108, 0.9163,
                       1.2040, 0.9808, 2.3026, 1.2040])
loss = losses.mean()
print(loss)
print(loss.shape, loss.ndim)
print(loss.item())
