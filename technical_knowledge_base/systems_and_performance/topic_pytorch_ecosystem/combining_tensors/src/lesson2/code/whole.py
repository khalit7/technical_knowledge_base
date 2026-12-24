import torch
import torch.nn.functional as F

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])
table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()

scores = table[x]                                # (B, T, V)
powers = scores.exp()                            # (B, T, V)
p = powers / powers.sum(dim=-1, keepdim=True)    # (B, T, V)
right = p.gather(2, y.unsqueeze(2)).squeeze(2)   # (B, T)
losses = -right.log()                            # (B, T)
assert losses.shape == y.shape
print(losses)
print(losses.mean())
print(F.cross_entropy(scores.reshape(8, 3), y.reshape(8)))
