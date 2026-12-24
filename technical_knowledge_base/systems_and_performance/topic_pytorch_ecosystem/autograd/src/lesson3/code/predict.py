import torch
import torch.nn.functional as F
from batches import batch                     # lesson 0's file

table = torch.zeros(43, 43, requires_grad=True)

def mean_loss(batches=100):
    total = 0
    for _ in range(batches):
        x, y = [torch.from_numpy(a) for a in batch()]
        total = total + F.cross_entropy(table[x], y)
    return total / batches

print(mean_loss())                            # keeps 100 records
with torch.no_grad():
    print(mean_loss())                        # keeps none
