import torch

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])
table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()

print(table[2])            # one row number: one row
scores = table[x]          # eight row numbers: eight rows
print(scores.shape)
print(scores[0, 0])        # window 0, place 0: an 's'
