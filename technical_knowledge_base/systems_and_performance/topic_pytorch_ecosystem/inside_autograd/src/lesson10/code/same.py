import torch
from hand import new_table

table = new_table()
table.requires_grad = True
part = table.exp()
kept = part.grad_fn._saved_result       # what the node keeps
print(kept.data_ptr() == part.data_ptr())
