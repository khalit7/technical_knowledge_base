import torch

A = torch.tensor([[1., 2., 0.], [0., 1., 3.]])
W = torch.tensor([[1., 0., 2., 1.], [0., 1., 1., 2.], [2., 1., 0., 0.]])
grid = torch.tensor([[10., 20., 30.], [40., 50., 60.]])
hidden = torch.ones(2, 5, 3)                   # (B, T, C)

print(torch.equal(torch.einsum("ij,ij->ij", grid, grid), grid * grid))
print(torch.equal(torch.einsum("ik,kj->ij", A, W), A @ W))
print(torch.equal(torch.einsum("btc,cv->btv", hidden, W), hidden @ W))
