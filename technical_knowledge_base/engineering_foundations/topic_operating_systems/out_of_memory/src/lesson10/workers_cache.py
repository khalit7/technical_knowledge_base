import torch
from torch.utils.data import DataLoader, Dataset

class Images(Dataset):
    def __init__(self):
        self.cache = {}
    def __len__(self):
        return 100_000
    def __getitem__(self, i):
        if i not in self.cache:
            self.cache[i] = torch.ones(1_000_000, dtype=torch.uint8)   # 1 MB, "decoded"
        return self.cache[i][:10]

if __name__ == '__main__':
    loader = DataLoader(Images(), batch_size=10, shuffle=True, num_workers=2, multiprocessing_context='fork')
    for step, batch in enumerate(loader):
        pass
