import torch
import torch.nn.functional as F

y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])
x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
table = torch.tensor([[0., 2., 1.], [1., 0., 1.], [2., 3., 0.]])
scores = table[x]
right = scores.permute(0, 2, 1)
wrong = scores.reshape(2, 3, 4)
print(F.cross_entropy(right, y, reduction="none")[0])  # window 0
print(F.cross_entropy(wrong, y, reduction="none")[0])
