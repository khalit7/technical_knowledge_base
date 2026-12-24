import torch.nn as nn

table = nn.Embedding(43, 32)
out = nn.Linear(32, 43)
print(table.weight.shape, out.weight.shape)
both = {"table": table, "out": out}
model = nn.ModuleDict(both)  # a ModuleList with names
print(sum(p.numel() for p in model.parameters()))
out.weight = table.weight  # one Parameter, two names
print(sum(p.numel() for p in model.parameters()))
print([name for name, _ in model.named_parameters()])
print(list(model.state_dict()))
