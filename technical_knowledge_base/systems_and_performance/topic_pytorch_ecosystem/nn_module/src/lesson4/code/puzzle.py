import torch
import torch.nn as nn
import torch.nn.functional as F
from batches import batch   # from lesson 0

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.table = nn.Embedding(43, 32)
        self.layers = [nn.Linear(32, 32), nn.Linear(32, 32)]
        self.out = nn.Linear(32, 43)

    def forward(self, x):
        h = self.table(x)   # 32 numbers each
        for layer in self.layers:
            h = F.relu(layer(h))
        return self.out(h)  # 43 scores

torch.manual_seed(0)
net = Net()
print("seen:", sum(p.numel() for p in net.parameters()))
optimiser = torch.optim.AdamW(net.parameters(), lr=0.003)
for step in range(300):
    x, y = [torch.from_numpy(a) for a in batch()]
    loss = F.cross_entropy(net(x), y)
    loss.backward()
    optimiser.step()        # the update
    optimiser.zero_grad()   # clear
    if step in (0, 1, 100, 299):
        print(f"step {step:3d}  loss {loss.item():.4f}")
