import torch
import torch.nn as nn
from torch.utils.data import Dataset
from page import batch, loss_of


class WithLoss(nn.Module):        # the Trainer wants the loss
    def __init__(self, gpt):      # from the model itself
        super().__init__()
        self.gpt = gpt

    def forward(self, input_ids, labels):
        return {"loss": loss_of(self.gpt, input_ids, labels)}


class Windows(Dataset):           # our batches, window by window
    def __init__(self, steps):
        pairs = [batch(step) for step in range(steps)]
        self.x = torch.cat([x for x, y in pairs])
        self.y = torch.cat([y for x, y in pairs])

    def __len__(self):
        return len(self.x)

    def __getitem__(self, i):
        return {"input_ids": self.x[i], "labels": self.y[i]}
