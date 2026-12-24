"""Lesson 8. An edit through a view changes both tensors, without an error."""
import torch
import by_hand

table = torch.tensor(by_hand.SCORES)
row = table[0]                      # a view: no copy
row[1] = 0.                         # "only my row"
print('row  ', [round(v, 4) for v in row.tolist()])
print('table', [[round(v, 4) for v in r] for r in table.tolist()])
print('same storage:', row.untyped_storage().data_ptr() == table.untyped_storage().data_ptr(), '  row._is_view():', row._is_view())
assert table[0, 1] == 0
table = torch.tensor(by_hand.SCORES)
row = table[[0]]                    # a list of row numbers: a copy
row[0, 1] = 0.
print('table[[0]] is a copy; the table keeps', round(table[0, 1].item(), 4))
assert table[0, 1] != 0
