import torch
import torch.nn.functional as F

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])   # now: seeh, esee
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])   # next: eehe, sees
table = torch.tensor([[0, 2, 1],                 # after e: e, h, s
                      [1, 0, 1],                 # after h
                      [2, 3, 0]])                # after s
scores = table[x]                                # one row per place
print(F.cross_entropy(scores, y))                # the loss
