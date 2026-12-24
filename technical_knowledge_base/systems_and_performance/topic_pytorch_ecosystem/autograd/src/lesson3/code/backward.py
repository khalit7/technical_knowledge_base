from hand import new_table, loss_of

table = new_table()
table.requires_grad = True            # I will want its slopes
print(table.grad)

loss = loss_of(table)                 # forward
loss.backward()                       # back: all nine slopes
print(table.grad)
