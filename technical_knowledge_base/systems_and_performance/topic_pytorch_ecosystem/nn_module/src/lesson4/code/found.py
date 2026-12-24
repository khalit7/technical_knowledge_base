import torch
import torch.nn as nn

class Six(nn.Module):
    def __init__(self):
        super().__init__()
        self.param = nn.Parameter(torch.zeros(2, 3))              # 6 numbers
        self.plain = torch.zeros(5, requires_grad=True)           # 5
        self.layer = nn.Linear(3, 4)                              # 12 + 4
        self.in_list = [nn.Linear(3, 2)]                          # 6 + 2
        self.in_modulelist = nn.ModuleList([nn.Linear(3, 1)])     # 3 + 1
        self.in_dict = {"a": nn.Linear(1, 1)}                     # 1 + 1

for name, p in Six().named_parameters():
    print(name, tuple(p.shape))
