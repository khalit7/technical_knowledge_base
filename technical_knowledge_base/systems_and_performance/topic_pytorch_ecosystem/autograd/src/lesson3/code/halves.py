from hand import x, y, new_table, loss_of

table = new_table()
table.requires_grad = True
for i in range(2):                          # one window at a time
    loss = loss_of(table, x[i], y[i]) / 2   # half of its mean
    loss.backward()                         # adds to table.grad
    print(table.grad[0])                    # row 'e'
