from datetime import timedelta
import torch
import torch.distributed as dist

dist.init_process_group("gloo", timeout=timedelta(seconds=5))
rank, calls = dist.get_rank(), 0

for step in range(3):
    if rank == 1 and step == 1:
        continue
    number = torch.tensor([10 * step + rank])
    calls += 1
    print(f"rank {rank}, call {calls}: add up, step {step}",
          flush=True)                  # before the call
    dist.all_reduce(number)
