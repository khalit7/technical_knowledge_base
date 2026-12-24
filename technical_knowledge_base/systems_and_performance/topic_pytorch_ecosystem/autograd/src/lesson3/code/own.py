import torch
from hand import x, y, new_table, loss_of

def own_loss(table):                                  # softmax by hand
    part = table[x].reshape(8, 3).exp()
    total = part.sum(dim=1, keepdim=True).detach()    # "just a number"
    prob = part / total
    return -prob[torch.arange(8), y.reshape(8)].log().mean()

def by_moving(fn, table, row, col, move=0.001):
    moved = table.detach().clone()
    moved[row, col] += move
    return (fn(moved).item() - fn(table).item()) / move

for fn in (loss_of, own_loss):
    table = new_table()
    table.requires_grad = True
    loss = fn(table)
    loss.backward()
    print(fn.__name__, f"loss {loss.item():.4f}")
    for row, col in ((0, 0), (0, 1), (1, 2), (2, 0)):
        print(f"  [{row}, {col}]  moved {by_moving(fn, table, row, col):7.4f}"
              f"   .grad {table.grad[row, col].item():7.4f}")
