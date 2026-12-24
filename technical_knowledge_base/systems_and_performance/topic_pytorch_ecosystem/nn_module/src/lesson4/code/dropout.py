import torch
import torch.nn as nn

torch.manual_seed(0)
drop = nn.Dropout(0.5)
h = torch.ones(8)
print(drop(h))
print(drop(h))
drop.eval()
print(drop(h))
print(drop(h))
