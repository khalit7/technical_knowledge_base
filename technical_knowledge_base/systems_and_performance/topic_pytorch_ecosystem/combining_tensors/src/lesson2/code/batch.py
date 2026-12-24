import torch

gen = torch.Generator().manual_seed(0)
# randn: random numbers of the given shape
hidden = torch.randn(8, 64, 256, generator=gen)   # (B, T, C)
W = torch.randn(256, 43, generator=gen)           # (C, V)
scores = hidden @ W
print(scores.shape)                               # (B, T, V)

one = hidden[5, 20] @ W                           # window 5, place 20, alone
# equal, up to about 0.0001?
print(torch.allclose(scores[5, 20], one, atol=1e-4))
