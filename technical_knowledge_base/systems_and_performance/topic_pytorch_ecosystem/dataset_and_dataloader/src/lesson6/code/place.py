import torch
from torch.utils.data import DataLoader
from windows import data


def batches(seed, taken=0):                    # taken: items already used
    gen = torch.Generator().manual_seed(seed)
    order = torch.randperm(len(data), generator=gen).tolist()
    return DataLoader(data, batch_size=2, sampler=order[taken:], generator=gen)


whole = [x.tolist() for x, y in batches(seed=0)]
rest = [x.tolist() for x, y in batches(seed=0, taken=2)]  # after one batch
print(whole)
print(rest == whole[1:])
