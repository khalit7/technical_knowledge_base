import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import Replicate, Shard, distribute_tensor

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))
weight = torch.tensor([[1., 2., 3., 4.],
                       [3., 1., 2., -3.]])
x = torch.tensor([2., 1., -1., 3.])
y = (distribute_tensor(weight, mesh, [Shard(1)])
     @ distribute_tensor(x, mesh, [Shard(0)]))         # a Partial
s = (distribute_tensor(weight, mesh, [Shard(0)])
     @ distribute_tensor(x, mesh, [Replicate()]))      # a Shard(0)

both = y.redistribute(placements=[Replicate()])        # add up
half = y.redistribute(placements=[Shard(0)])           # add up, share out
total = s.sum()                                        # of all results
true = total.full_tensor().item()                      # every rank calls
for r in range(2):
    if r == rank:
        print(f"rank {rank}: parts {y.to_local().tolist()},",
              f"Replicate {both.to_local().tolist()},",
              f"Shard(0) {half.to_local().tolist()}", flush=True)
        print(f"rank {rank}: y[1].item() is {y[1].item()}, after",
              f"redistribute it is {both[1].item()}", flush=True)
        print(f"rank {rank}: s.sum().item() is {total.item()},",
              f"with full_tensor() it is {true}", flush=True)
    dist.barrier()

dist.destroy_process_group()
