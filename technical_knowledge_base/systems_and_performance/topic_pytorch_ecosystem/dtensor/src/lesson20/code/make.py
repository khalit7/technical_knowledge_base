import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import Replicate, Shard, distribute_tensor

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))          # two ranks, processor
weight = torch.tensor([[1., 2., 3., 4.],
                       [3., 1., 2., -3.]])

for placement in (Shard(0), Shard(1), Replicate()):
    w = distribute_tensor(weight, mesh, [placement])
    for r in range(2):                        # rank 0, then rank 1
        if r == rank:
            print(f"rank {rank}: {w.placements[0]!r:14}",
                  f"whole {tuple(w.shape)}, here {w.to_local().tolist()}",
                  flush=True)
        dist.barrier()

w = distribute_tensor(weight, mesh, [Shard(1)])
whole = w.full_tensor()                       # every rank calls
if rank == 0:
    print("put together:", whole.tolist())

dist.destroy_process_group()
