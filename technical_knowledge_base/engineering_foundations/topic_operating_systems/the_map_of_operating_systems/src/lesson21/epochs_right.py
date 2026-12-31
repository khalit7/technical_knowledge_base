import numpy as np
from torch.utils.data import DataLoader, Dataset

class Rows(Dataset):
    def __init__(self):
        self.rows = np.arange(4_000_000) + 0.5
    def __len__(self):
        return 400
    def __getitem__(self, i):                # the sum of 10,000 rows
        return sum(self.rows[i * 10_000:(i + 1) * 10_000])

if __name__ == "__main__":
    loader = DataLoader(Rows(), batch_size=10, shuffle=True,
                        num_workers=6, persistent_workers=True,
                        multiprocessing_context="fork")
    for epoch in range(1, 9):
        for batch in loader:
            pass
        print("epoch", epoch, "done", flush=True)
