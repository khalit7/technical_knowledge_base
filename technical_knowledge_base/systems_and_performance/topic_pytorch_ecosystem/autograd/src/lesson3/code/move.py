from hand import new_table, loss_of

table = new_table()
moved = table.clone()
moved[0, 1] += 0.001                  # row 'e', column 'h'

before = loss_of(table).item()
after = loss_of(moved).item()
print(f"{before:.6f}  {after:.6f}")
print(f"{(after - before) / 0.001:.4f}")
