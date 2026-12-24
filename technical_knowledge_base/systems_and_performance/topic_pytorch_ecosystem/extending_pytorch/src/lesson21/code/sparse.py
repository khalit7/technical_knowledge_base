import torch

sparse = torch.tensor([0., 2., 1.]).to_sparse()


def softmax_sparse(x, dim, half_to_float):
    return torch.softmax(x.to_dense(), dim)    # makes the zeros, then as usual


library = torch.library.Library("aten", "IMPL")
library.impl("_softmax", softmax_sparse, "SparseCPU")
print(torch.softmax(sparse, dim=0))
