import os, sys
import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset

class Rows(Dataset):
    def __len__(self):
        return 320
    def __getitem__(self, i):                    # NumPy multiplies two matrices
        a = np.random.rand(200, 200).astype(np.float32)
        return torch.from_numpy(a @ a)

def threads(pid):
    return len(os.listdir(f"/proc/{pid}/task"))

model = torch.nn.Linear(200, 200)
batches = iter(DataLoader(Rows(), batch_size=16, num_workers=4,
                          multiprocessing_context="fork"))
for step, batch in enumerate(batches):
    model(batch).sum().backward()
    if step == 5:
        print("trainer:", threads(os.getpid()), "threads, workers:",
              *[threads(w.pid) for w in batches._workers], flush=True)
