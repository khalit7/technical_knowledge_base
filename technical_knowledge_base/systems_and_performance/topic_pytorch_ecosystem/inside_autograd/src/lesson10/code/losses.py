import torch
import torch.nn.functional as F
from torch import nn

torch.manual_seed(0)
model = nn.Sequential(nn.Embedding(43, 32), nn.Linear(32, 32),
                      nn.ReLU(), nn.Linear(32, 43))
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)

now = torch.arange(8)                   # 8 characters
scores = model(now)                     # one forward pass
loss_a = F.cross_entropy(scores, now)   # the same 8 came next
loss_b = scores.pow(2).mean()           # large scores cost

loss_a.backward(retain_graph=True)      # keep the numbers: once more
optimizer.step()                        # writes into the weights
loss_b.backward()
