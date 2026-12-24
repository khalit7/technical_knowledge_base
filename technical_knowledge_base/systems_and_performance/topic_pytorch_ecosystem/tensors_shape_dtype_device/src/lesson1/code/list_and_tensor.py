import torch

numbers = [2, 0, 0, 1, 0, 2, 0, 0]   # s e e h e s e e
ids = torch.tensor(numbers)          # the same as a tensor

print([n == 0 for n in numbers])     # one number after the other
print(ids == 0)                      # one operation on all
