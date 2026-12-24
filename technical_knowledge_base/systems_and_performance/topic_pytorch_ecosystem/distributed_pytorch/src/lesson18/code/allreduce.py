import torch
import torch.distributed as dist

dist.init_process_group("gloo")
rank = dist.get_rank()

mine = [1., 2., 3.] if rank == 0 else [10., 20., 40.]
values = torch.tensor(mine)
dist.all_reduce(values)                    # both ranks make this call
print(f"rank {rank} had {mine}, now has {values.tolist()}")

dist.destroy_process_group()
