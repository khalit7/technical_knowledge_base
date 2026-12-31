# WRONG on purpose: every batch is kept, and each holds a number
import os, sys
import torch
from torch.utils.data import DataLoader, Dataset

class Small(Dataset):
    def __len__(self):
        return 5000
    def __getitem__(self, i):
        return (torch.zeros(4), torch.zeros(1)) if how == "pairs" else torch.zeros(4)

how = sys.argv[1]
if __name__ == "__main__":
    if how == "file_system":
        torch.multiprocessing.set_sharing_strategy("file_system")
    kept = []
    try:
        for batch in DataLoader(Small(), batch_size=2, num_workers=2, multiprocessing_context="fork"):
            kept.append(batch.clone() if how == "clone" else batch)
    except RuntimeError as e:
        print(e)
    print(f"{how}: {len(kept):,} batches kept, {len(os.listdir('/proc/self/fd')):,} numbers open")
