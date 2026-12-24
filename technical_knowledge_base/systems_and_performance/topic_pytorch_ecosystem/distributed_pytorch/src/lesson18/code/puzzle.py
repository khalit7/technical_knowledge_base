import time
from datetime import timedelta
import torch
import torch.distributed as dist

# the limit is normally 30 minutes
dist.init_process_group("gloo", timeout=timedelta(seconds=5))
rank = dist.get_rank()

for step in range(3):
    if rank == 1 and step == 1:      # nothing to bring
        continue
    number = torch.tensor([10 * step + rank])   # 20 and 21 in step 2
    dist.all_reduce(number)            # add up both numbers
    print(f"rank {rank}, step {step}: the sum is {number.item()}",
          flush=True)

if rank == 1:
    time.sleep(8)                      # busy with other work
