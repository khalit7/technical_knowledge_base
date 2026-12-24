"""Lesson 9. Two errors that look alike: a kernel that was found and does not know this dtype, and a kernel that does not exist."""
import torch

has = torch._C._dispatch_has_kernel_for_dispatch_key          # asks the dispatcher's table
table = torch.tensor([[0, 2, 1], [1, 0, 1], [2, 3, 0]])       # whole numbers: dtype int64
print('table.dtype', table.dtype, '  a CPU kernel for aten::_softmax:', has('aten::_softmax', 'CPU'))
try:
    torch.softmax(table[0], dim=-1)
except NotImplementedError as e:
    print(type(e).__name__ + ':', e)                          # raised inside the CPU kernel, when it looks at the dtype
print('with table.float():', [round(v, 4) for v in torch.softmax(table.float()[0], dim=-1).tolist()])
sparse = torch.eye(3).to_sparse()                             # only the numbers that are not zero are stored: another backend
print('a SparseCPU kernel for aten::sigmoid_:', has('aten::sigmoid_', 'SparseCPU'))
try:
    torch.sigmoid_(sparse)
except NotImplementedError as e:
    print(type(e).__name__ + ':', str(e).split(' This could be because')[0])      # raised by the dispatcher
assert has('aten::_softmax', 'CPU') and not has('aten::sigmoid_', 'SparseCPU')
