import torch

a = torch.arange(1_000_000.).reshape(1000, 1000)
b = a.t()                   # rows become columns

a[0, 2] = -1                # we change a, not b
print(b[2, 0])

print(a.data_ptr() == b.data_ptr())    # the same address?

print(a.view(1_000_000).shape)         # one long row: works
print(b.view(1_000_000).shape)         # the same for b
