import torch
from hand import loss_of

exps = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]],
                    requires_grad=True)
table = exps.log()                    # the result of an operation
loss_of(table).backward()
print(exps.is_leaf, table.is_leaf)
print(exps.grad[0])
print(table.grad)
