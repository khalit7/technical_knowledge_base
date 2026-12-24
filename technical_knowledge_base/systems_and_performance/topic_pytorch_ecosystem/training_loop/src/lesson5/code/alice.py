import torch
import torch.nn as nn
import torch.nn.functional as F

text = open("book.txt", encoding="ascii").read()
chars = sorted(set(text))                          # 65 different characters
ids = torch.tensor([chars.index(c) for c in text])
cut = len(ids) * 9 // 10
train_ids, val_ids = ids[:cut], ids[cut:]          # the last tenth is kept apart


class TableModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.table = nn.Parameter(torch.zeros(65, 65))

    def forward(self, x):
        return self.table[x]                       # 65 scores a place


def batch(gen):                                    # 8 windows of 64 characters
    start = torch.randint(len(train_ids) - 64, (8,), generator=gen)
    at = start[:, None] + torch.arange(64)         # (8, 1) + (64,): (8, 64)
    return train_ids[at], train_ids[at + 1]        # now, and one later


def loss_of(model, x, y):
    return F.cross_entropy(model(x).reshape(-1, 65), y.reshape(-1))
