import torch
import torch.distributed as dist

dist.init_process_group("gloo")
rank = dist.get_rank()

for step in range(3):
    value = 10 * step + rank
    if rank == 1 and step == 1:
        value = 0                      # nothing to add, but call
    number = torch.tensor([value])
    dist.all_reduce(number)
    print(f"rank {rank}, step {step}: the sum is {number.item()}",
          flush=True)

dist.destroy_process_group()
