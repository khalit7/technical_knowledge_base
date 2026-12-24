import os
import torch.distributed as dist

dist.init_process_group("gloo")            # meet the other processes
rank, world_size = dist.get_rank(), dist.get_world_size()

number = 100
number = number + rank                     # only this process's number
print(f"rank {rank} of {world_size}, process {os.getpid()}, "
      f"number {number}")

dist.destroy_process_group()               # say goodbye
