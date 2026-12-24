import torch
import torch.distributed as dist

dist.init_process_group("gloo")
rank = dist.get_rank()

part = torch.tensor([1., 2.] if rank == 0 else [10., 20.])
whole = torch.empty(4)                         # room for both parts
dist.all_gather_into_tensor(whole, part)
print(f"rank {rank} gathers {whole.tolist()}", flush=True)
dist.barrier()

slopes = torch.tensor([1., 2., 3., 4.] if rank == 0
                      else [10., 20., 30., 50.])
mine = torch.empty(2)                          # room for my part
dist.reduce_scatter_tensor(mine, slopes)
print(f"rank {rank} keeps {mine.tolist()} of the sum", flush=True)

dist.destroy_process_group()
