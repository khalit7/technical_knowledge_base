import torch
from page import loss_of

text = open("book.txt").read()               # the whole story
chars = sorted(set(text))                    # 65 characters
ids = torch.tensor([chars.index(c) for c in text])
cut = len(ids) * 9 // 10
train_ids, val_ids = ids[:cut], ids[cut:]    # the last tenth


def batch(gen):
    start = torch.randint(len(train_ids) - 64, (8,), generator=gen)
    at = start[:, None] + torch.arange(64)
    return train_ids[at], train_ids[at + 1]


@torch.no_grad()
def evaluate(model):
    n = (len(val_ids) - 1) // 64 * 64               # whole windows
    x, y = val_ids[:n].view(-1, 64), val_ids[1:n + 1].view(-1, 64)
    model.eval()
    loss = loss_of(model, x, y).item()
    model.train()
    return loss
