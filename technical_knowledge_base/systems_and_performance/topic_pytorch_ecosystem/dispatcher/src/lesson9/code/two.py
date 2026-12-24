from stops import stops
import torch

whole = torch.tensor([0, 2, 1])
sparse = torch.tensor([0., 2., 1.]).to_sparse()

for t in (whole, sparse):
    print("\n".join(stops(lambda: torch.softmax(t, dim=0))), "\n")
