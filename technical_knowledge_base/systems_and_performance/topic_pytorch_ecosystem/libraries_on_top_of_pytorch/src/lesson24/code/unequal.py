import torch
import torch.nn.functional as F
from gpt import GPT
from page import batch, chars


def unequal_windows():                      # 124, 10, 90, 13 count
    x, y = batch(0)
    for row, length in enumerate([64, 60, 4, 6, 50, 40, 8, 5]):
        y[row, length:] = -100
    return [{"input_ids": a, "labels": b} for a, b in zip(x, y)]


def length(model):                          # of all slopes together
    slopes = [p.grad for p in model.parameters()]
    return f"length {torch.nn.utils.get_total_norm(slopes):.1f}"


def away(model):                            # from the whole batch
    torch.manual_seed(0)
    other = GPT(len(chars))                 # the same start
    data = unequal_windows()
    x, y = (torch.stack([w[k] for w in data])
            for k in ("input_ids", "labels"))
    F.cross_entropy(other(x).flatten(0, 1), y.flatten()).backward()
    flat = lambda m: torch.cat([p.grad.flatten() for p in m.parameters()])
    whole = flat(other)
    return f"{(flat(model) - whole).norm() / whole.norm():.1%} away"
