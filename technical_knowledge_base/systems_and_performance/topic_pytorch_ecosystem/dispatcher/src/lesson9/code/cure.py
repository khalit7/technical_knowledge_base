import torch

whole = torch.tensor([0, 2, 1])
sparse = torch.tensor([0., 2., 1.]).to_sparse()
print(torch.softmax(whole.float(), dim=0))
print(torch.softmax(sparse.to_dense(), dim=0))
