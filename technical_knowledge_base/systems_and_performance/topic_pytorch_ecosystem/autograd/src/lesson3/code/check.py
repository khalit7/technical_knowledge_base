from torch.autograd import gradcheck
from hand import new_table, loss_of

table = new_table().double()          # float64
table.requires_grad = True
print(gradcheck(loss_of, table))
