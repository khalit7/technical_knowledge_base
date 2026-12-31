"""The same with DataLoaders that fork: 20 loaders of two workers each, started after the trainer has calculated with many threads."""
import torch
from torch.utils.data import DataLoader, Dataset
class Work(Dataset):
    def __len__(self): return 8
    def __getitem__(self, i): a = torch.randn(500, 500); return (a @ a).sum()
if __name__ == "__main__":
    a = torch.randn(2000, 2000); a @ a
    for r in range(20): assert len(list(DataLoader(Work(), num_workers=2, multiprocessing_context="fork", timeout=20))) == 8
    print("20 of 20 loaders finished")
