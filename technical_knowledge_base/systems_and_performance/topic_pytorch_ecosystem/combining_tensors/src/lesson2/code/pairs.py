import torch

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])
table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
p = torch.softmax(table[x], dim=-1)      # (2, 4, 3): probabilities

flat = p.reshape(8, 3)                   # one row for each place
answers = y.reshape(8)                   # one answer for each place
print(flat[:, answers].shape)            # not what we want
print(flat[torch.arange(8), answers])    # one number for each place
