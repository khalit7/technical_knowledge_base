from hand import new_table, loss_of

table = new_table()
table.requires_grad = True
loss_of(table).backward()             # forward and backward
print(table.grad[0])                  # row 'e'
loss_of(table).backward()             # once more, nothing cleared
print(table.grad[0])
