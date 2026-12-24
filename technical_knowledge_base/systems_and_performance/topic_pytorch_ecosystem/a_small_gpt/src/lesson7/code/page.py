import torch
import torch.nn.functional as F

text = open("alice.txt").read()                   # the page of lesson 0
chars = sorted(set(text))                         # its 43 characters
ids = torch.tensor([chars.index(c) for c in text])


def batch(step):                                  # the same batch on every run
    gen = torch.Generator().manual_seed(1000 + step)
    start = torch.randint(len(ids) - 65, (8,), generator=gen)
    at = start[:, None] + torch.arange(64)        # (8, 64)
    return ids[at], ids[at + 1]                   # now, and one later


def loss_of(model, x, y):
    scores = model(x)                             # (B, T, V)
    V = scores.shape[-1]
    return F.cross_entropy(scores.reshape(-1, V), y.reshape(-1))


def optimiser_for(model):                         # AdamW, lesson 5
    tables = [p for p in model.parameters() if p.dim() >= 2]
    lists = [p for p in model.parameters() if p.dim() < 2]
    return torch.optim.AdamW(
        [{"params": tables, "weight_decay": 0.1},
         {"params": lists, "weight_decay": 0.0}],
        lr=6e-4, betas=(0.9, 0.95))
