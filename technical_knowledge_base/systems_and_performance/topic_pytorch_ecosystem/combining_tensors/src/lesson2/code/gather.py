import torch

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])
table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
p = torch.softmax(table[x], dim=-1)            # (2, 4, 3)

right = p.gather(2, y.unsqueeze(2))            # (2, 4, 1)
print(right.shape)
print(right.squeeze(2))                        # (2, 4)
