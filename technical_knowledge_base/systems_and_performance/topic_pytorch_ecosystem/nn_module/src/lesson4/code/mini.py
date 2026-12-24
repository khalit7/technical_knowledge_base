import torch
import torch.nn as nn

class MiniModule:
    def __init__(self):
        self.__dict__["found"] = {}               # name -> object

    def __setattr__(self, name, value):           # at self.name = value
        self.__dict__[name] = value               # keep it, as always
        if isinstance(value, (nn.Parameter, MiniModule)):
            self.found[name] = value              # and note it

    def named_parameters(self, before=""):
        for name, value in self.found.items():
            if isinstance(value, nn.Parameter):
                yield before + name, value
            else:                                 # a module: ask it
                yield from value.named_parameters(before + name + ".")

class Layer(MiniModule):
    def __init__(self):
        super().__init__()
        self.weight = nn.Parameter(torch.zeros(32, 32))

class Model(MiniModule):
    def __init__(self):
        super().__init__()
        self.table = nn.Parameter(torch.zeros(43, 32))
        self.one = Layer()
        self.many = [Layer(), Layer()]

for name, p in Model().named_parameters():
    print(name, tuple(p.shape))
