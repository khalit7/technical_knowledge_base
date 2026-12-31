import sys
import numpy as np
from torch.utils.data import DataLoader, Dataset

class Names(Dataset):
    def __init__(self, names): self.names = names
    def __len__(self): return len(self.names)
    def __getitem__(self, i): return len(self.names[i])          # only read

def own(pid):                                                    # MB in frames that only this process uses
    return sum(int(line.split()[1]) * 1024 for line in open(f'/proc/{pid}/smaps_rollup')
               if line.startswith(('Private_Clean', 'Private_Dirty'))) / 1e6

if __name__ == '__main__':
    kind, method = sys.argv[1:]
    names = [f'/data/shard_{i % 1000:04d}/sample_{i:08d}.jpg' for i in range(1_000_000)]
    if kind == 'array':
        names = np.array([name.encode() for name in names])     # one block of bytes, 36 for each name
    loader = DataLoader(Names(names), batch_size=1000, shuffle=True, num_workers=2, multiprocessing_context=method)
    batches = iter(loader)
    for n in range(1, 1001):
        next(batches)
        if n in (1, 50, 200, 500, 990):
            print(f'{n:4} batches:', *[f'worker {k} {own(w.pid):4.0f} MB' for k, w in enumerate(batches._workers)], flush=True)
