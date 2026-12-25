import torch
import torch.nn.functional as F
from gpt import GPT
from page import batch, chars

x, y = batch(0)                           # 8 windows
for row, length in enumerate([64, 60, 4, 6, 50, 40, 8, 5]):
    y[row, length:] = -100                # the rest is filler
pieces = [(x[i:i + 2], y[i:i + 2]) for i in range(0, 8, 2)]
counts = [(b != -100).sum().item() for a, b in pieces]
print("characters that count:", counts, "in all", sum(counts))

torch.manual_seed(0)
model = GPT(len(chars))


def loss_sum(x, y):                       # -100 is left out
    scores = model(x).flatten(0, 1)
    return F.cross_entropy(scores, y.flatten(), reduction="sum")


def slopes(parts):                        # one backward per part
    model.zero_grad()
    for loss in parts:
        loss.backward()
    return torch.cat([p.grad.flatten() for p in model.parameters()])


whole = slopes([loss_sum(x, y) / 237])
means = slopes(loss_sum(a, b) / n / 4
               for (a, b), n in zip(pieces, counts))
right = slopes(loss_sum(a, b) / 237 for a, b in pieces)
for name, s in (("mean of means", means), ("sum / 237", right)):
    away = (s - whole).norm() / whole.norm()
    print(f"{name:14} {away.item():.1%} away from the whole batch")
