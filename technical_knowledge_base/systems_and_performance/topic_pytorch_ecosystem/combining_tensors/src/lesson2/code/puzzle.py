import torch

guess = torch.tensor([1., 2., 3., 4., 5., 6., 7., 8.])
truth = torch.tensor([[1.], [2.], [3.], [4.], [5.], [6.], [7.], [8.]])

loss = ((guess - truth) ** 2).mean()     # ** 2: every number times itself
print(loss)
