# 100 MB in the dataset, as a NumPy array and as a torch tensor, workers by forkserver: what each worker has of its own
import numpy as np, torch
from torch.utils.data import DataLoader, Dataset

class Data(Dataset):
    def __init__(self, data): self.data = data
    def __len__(self): return 1000
    def __getitem__(self, i): return int(self.data[i * 100_000])

def own(pid):
    return sum(int(line.split()[1]) * 1024 for line in open(f'/proc/{pid}/smaps_rollup') if line.startswith(('Private_Clean', 'Private_Dirty'))) / 1e6

if __name__ == '__main__':
    for name, data in (('NumPy array', np.ones(100_000_000, np.uint8)), ('torch tensor', torch.ones(100_000_000, dtype=torch.uint8))):
        for method in ('forkserver', 'spawn'):
            batches = iter(DataLoader(Data(data), batch_size=10, num_workers=2, multiprocessing_context=method))
            for _ in range(20): next(batches)
            print(f'{name:12} {method:10} own MB:', *[f'{own(w.pid):.0f}' for w in batches._workers], flush=True)
            del batches
