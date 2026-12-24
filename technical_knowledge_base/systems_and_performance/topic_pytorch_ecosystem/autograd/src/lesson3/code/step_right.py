import torch
from hand import new_table, loss_of

table = new_table()
table.requires_grad = True
for step in range(3):
    loss = loss_of(table)             # forward, recorded
    loss.backward()                   # adds to table.grad
    with torch.no_grad():             # from here: do not record
        table -= 4 * table.grad       # the update
    table.grad = None                 # clear
    print(f"{loss.item():.4f}  {table[0, 1].item():.4f}")
