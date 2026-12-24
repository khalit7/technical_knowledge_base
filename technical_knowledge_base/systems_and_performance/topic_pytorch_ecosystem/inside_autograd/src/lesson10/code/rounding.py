import torch
from hand import new_table, loss_of

class RoundPass(torch.autograd.Function):
    @staticmethod
    def forward(ctx, t):
        return t.round()

    @staticmethod
    def backward(ctx, slope):
        return slope                        # as if nothing was rounded

for name, rounded in (("round", torch.round),
                      ("RoundPass", RoundPass.apply)):
    table = new_table()
    table.requires_grad = True
    print(name)
    for step in range(30):
        loss = loss_of(rounded(table))
        if step in (0, 1, 10, 29):
            print(f"  step {step:2}   loss {loss.item():.4f}")
        loss.backward()
        with torch.no_grad():
            table -= 4 * table.grad
        table.grad = None
