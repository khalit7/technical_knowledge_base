import time
import torch
from torch.utils.data import DataLoader, Dataset

class Pictures(Dataset):
    def __len__(self):
        return 512
    def __getitem__(self, i):
        return torch.zeros(3, 224, 224)

if __name__ == "__main__":
    for batch in DataLoader(Pictures(), batch_size=64, num_workers=2, multiprocessing_context="forkserver"):
        time.sleep(0.5)                         # stands for a training step
    print("all batches have arrived")
