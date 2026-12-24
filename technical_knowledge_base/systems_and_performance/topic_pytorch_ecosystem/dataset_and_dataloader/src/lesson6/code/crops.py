import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset, get_worker_info


class Crops(Dataset):                          # 8 pages, cut at a random place
    def __init__(self):
        self.rng = np.random.default_rng(0)    # a generator of our own

    def __len__(self):
        return 8

    def __getitem__(self, i):
        own = int(self.rng.integers(100))      # drawn from our own
        torchs = int(torch.randint(100, (1,)))  # drawn from PyTorch's
        return i, get_worker_info().id, own, torchs


if __name__ == "__main__":
    torch.manual_seed(1)
    loader = DataLoader(Crops(), batch_size=4, num_workers=2)
    for epoch in range(2):
        for i, worker, own, torchs in loader:
            print("epoch", epoch, "worker", int(worker[0]), "pages",
                  i.tolist(), "own", own.tolist(), "torch", torchs.tolist())
