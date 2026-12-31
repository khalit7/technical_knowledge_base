import sys
import torch
from torch.utils.data import DataLoader, Dataset

size = int(sys.argv[1])

class Pictures(Dataset):
    def __len__(self):
        return 64
    def __getitem__(self, i):
        return torch.zeros(3, size, size)

if __name__ == "__main__":
    for batch in DataLoader(Pictures(), batch_size=64, num_workers=1, multiprocessing_context="fork"):
        print(f"{batch.numel() * 4:,} bytes")
