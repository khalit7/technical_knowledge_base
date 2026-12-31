"""The job: a small training run. python train.py [steps] [workers] [folder]
SIGTERM (kill, docker stop, a cluster) asks it to stop: it finishes the step, saves a checkpoint and ends with 0."""
import os, signal, sys
import numpy as np
import torch
from torch.utils.data import DataLoader, Dataset

steps = int(sys.argv[1]) if len(sys.argv) > 1 else 100
workers = int(sys.argv[2]) if len(sys.argv) > 2 else 2
folder = sys.argv[3] if len(sys.argv) > 3 else '/tmp/job'


class Rows(Dataset):
    """The dataset file, seen as a table of 10,000 rows of 256 numbers. Nothing is read before a row is used."""
    def __init__(self, path):
        self.table = np.memmap(path, dtype=np.float32, mode='r').reshape(-1, 256)

    def __len__(self):
        return len(self.table)

    def __getitem__(self, i):
        row = torch.tensor(self.table[i])
        return row[:255], row[255].long()


def save(state, path):
    """Write beside, force it to the disk, then give it the old name."""
    with open(path + '.tmp', 'wb') as f:
        torch.save(state, f)
        f.flush()
        os.fsync(f.fileno())
    os.rename(path + '.tmp', path)
    names = os.open(os.path.dirname(path), os.O_RDONLY)  # the folder too: it holds the name
    os.fsync(names)
    os.close(names)


stop = False


def please_stop(number, frame):
    global stop
    stop = True


def hello(worker):
    signal.signal(signal.SIGTERM, signal.SIG_DFL)        # a worker inherits please_stop: put the default back
    print(f'worker {worker} is process {os.getpid()}, started by {os.getppid()}', flush=True)


signal.signal(signal.SIGTERM, please_stop)
torch.manual_seed(0)
torch.set_num_threads(2)
print(f'trainer is process {os.getpid()}', flush=True)
model = torch.nn.Sequential(torch.nn.Linear(255, 128), torch.nn.ReLU(), torch.nn.Linear(128, 10))
optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
batches = DataLoader(Rows(folder + '/data.bin'), batch_size=64, shuffle=True, num_workers=workers, worker_init_fn=hello)

step = 0
while step < steps and not stop:
    for features, label in batches:                      # one round is one epoch: 157 batches
        loss = torch.nn.functional.cross_entropy(model(features), label)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        step += 1
        if step % 50 == 0:
            print(f'step {step} loss {loss.item():.3f}', flush=True)
        if step == steps or stop:
            break

save({'step': step, 'model': model.state_dict()}, folder + '/ckpt.pt')
print(f"{'stopped' if stop else 'finished'} at step {step}, checkpoint saved", flush=True)
