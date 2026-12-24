import torch

# e to the power of each score
powers = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]])

bad = powers / powers.sum(dim=1)                 # (3, 3) / (3,)
good = powers / powers.sum(dim=1, keepdim=True)  # (3, 3) / (3, 1)
print(bad)
print(good)
print(torch.allclose(bad.sum(dim=1), torch.ones(3)))
print(torch.allclose(good.sum(dim=1), torch.ones(3)))
