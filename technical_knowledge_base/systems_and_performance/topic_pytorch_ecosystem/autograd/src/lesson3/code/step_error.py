from hand import new_table, loss_of

table = new_table()
table.requires_grad = True
loss_of(table).backward()
table -= 4 * table.grad               # the update, and no no_grad
