import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import Replicate, Shard, distribute_tensor

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))
weight = torch.tensor([[1., 2., 3., 4.],
                       [3., 1., 2., -3.]])
inputs = torch.tensor([2., 1., -1., 3.])
factors = torch.tensor([1., 2.])                  # become the slopes


def make(tensor, placement):
    return distribute_tensor(tensor, mesh, [placement])


for cut, for_w, for_x, for_y in (
        ("results", Shard(0), Replicate(), Shard(0)),
        ("inputs", Shard(1), Shard(0), Replicate())):
    w = make(weight, for_w).requires_grad_()
    x = make(inputs, for_x).requires_grad_()
    y = (w @ x).redistribute(placements=[for_y])  # adds up if needed
    loss = (y * make(factors, for_y)).sum()       # 1·y[0] + 2·y[1]
    loss.backward()
    for r in range(2):
        if r == rank:
            print(f"cut the {cut}, rank {rank}:",
                  f"x {x.grad.to_local().tolist()}",
                  f"{x.grad.placements[0]!r}\n"
                  f"    w {w.grad.to_local().tolist()}", flush=True)
        dist.barrier()

dist.destroy_process_group()
