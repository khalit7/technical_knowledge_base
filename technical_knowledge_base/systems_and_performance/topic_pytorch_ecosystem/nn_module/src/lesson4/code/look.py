import torch
import torch.nn as nn

class LookBack(nn.Module):
    def __init__(self):
        super().__init__()
        self.table = nn.Embedding(3, 2)   # 3 characters
        lower = torch.ones(4, 4).tril()   # 0 above the diagonal
        self.back = lower / lower.sum(dim=1, keepdim=True)

    def forward(self, x):
        return self.back @ self.table(x)  # (4, 4) @ (2, 4, 2)

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])  # seeh, esee
model = LookBack()
print(model.back)
print(model(x).shape)
model.to(torch.float64)
print(model(x).shape)
