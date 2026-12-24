import torch
from hand import new_table

class OwnExp(torch.autograd.Function):
    @staticmethod
    def forward(ctx, t):
        result = t.exp()
        ctx.save_for_backward(result)       # keep it, and its counter
        return result

    @staticmethod
    def backward(ctx, slope):               # the slope for the result
        result, = ctx.saved_tensors
        return slope * result               # the slope for t

table = new_table().double()                # float64, for the check
table.requires_grad = True
print(OwnExp.apply(table).grad_fn.name())
print(torch.autograd.gradcheck(OwnExp.apply, (table,)))
