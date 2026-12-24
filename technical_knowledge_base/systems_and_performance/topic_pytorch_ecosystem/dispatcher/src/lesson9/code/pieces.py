import torch
import torch.nn.functional as F
from watch import Watch

x = torch.ones(8, 3)               # 8 places, 3 numbers each
weight = torch.ones(5, 3)          # as nn.Linear(3, 5) stores it
bias = torch.ones(5)
y = torch.zeros(8, dtype=torch.long)

for name, call in [("softmax", lambda: torch.softmax(x, 1)),
                   ("linear", lambda: F.linear(x, weight, bias)),
                   ("cross_entropy", lambda: F.cross_entropy(x, y)),
                   ("relu", lambda: torch.relu(x))]:
    with Watch() as seen:
        call()
    print(f"{name:14}", ", ".join(seen.names))

layer = torch.nn.Linear(3, 5)
print(layer(x).grad_fn.name())
