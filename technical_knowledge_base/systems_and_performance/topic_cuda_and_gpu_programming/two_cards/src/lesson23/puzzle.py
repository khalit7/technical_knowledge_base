import os
from datetime import timedelta
import torch
import torch.distributed as dist

rank = int(os.environ["RANK"])                # 0 or 1
torch.cuda.set_device(rank)                   # one card for each
# the limit is normally 10 minutes
dist.init_process_group("nccl", timeout=timedelta(seconds=8))

n = 1000 + rank                               # 1,000 and 1,001
i = torch.arange(1., n + 1, device="cuda")    # 1, 2, 3, ...
x = i * (1 + rank)                            # card 1: 2, 4, 6, ...
dist.all_reduce(x)                            # so the sums are 3, 6, 9
print(f"card {rank}: called, going on", flush=True)

torch.cuda.synchronize()                      # wait for the card
right = (x == 3 * i).sum().item()
print(f"card {rank}: {right} of {n} sums are right", flush=True)
