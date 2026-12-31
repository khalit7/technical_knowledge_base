import time
import torch
from torch.utils.data import DataLoader, Dataset

class Pictures(Dataset):
    def __len__(self):
        return 320                           # 20 batches of 16
    def __getitem__(self, i):
        return torch.ones(500_000)           # 500,000 x 4 bytes = 2 MB

if __name__ == "__main__":
    for batch in DataLoader(Pictures(), batch_size=16, num_workers=2):
        print("a batch arrived", flush=True)
        time.sleep(0.1)                      # in the place of a training step
