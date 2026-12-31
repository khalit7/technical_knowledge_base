# WRONG on purpose: the trainer opens the file once, and all workers get this open file
import torch
from torch.utils.data import DataLoader, Dataset

with open("table.txt", "wb") as f:
    for i in range(100_000):
        f.write(b"row %06d\n" % i)              # every row has 11 bytes

class Rows(Dataset):
    def __init__(self):
        self.file = open("table.txt", "rb")
    def __len__(self):
        return 100_000
    def __getitem__(self, i):
        self.file.seek(i * 11)                  # go to row i
        return self.file.read(11) == b"row %06d\n" % i

for workers in (0, 1, 2):
    loader = DataLoader(Rows(), batch_size=100, shuffle=True, num_workers=workers,
                        multiprocessing_context="fork" if workers else None)
    right = sum(int(batch.sum()) for batch in loader)
    print(f"{workers} workers: {100_000 - right:,} of 100,000 rows are wrong")
