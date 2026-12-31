import sys
from torch.utils.data import DataLoader, Dataset
cfg = {"size": 224}

class Pictures(Dataset):
    def __len__(self): return 2
    def __getitem__(self, i): return cfg["size"]

if __name__ == "__main__":
    cfg["size"] = 336
    for method in ("fork", "forkserver", "spawn"):
        loader = DataLoader(Pictures(), num_workers=2, multiprocessing_context=method)
        print(method, sorted(int(x) for x in loader))
