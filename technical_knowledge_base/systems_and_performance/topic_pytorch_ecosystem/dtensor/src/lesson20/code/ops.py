import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import Replicate, Shard, distribute_tensor
from torch.distributed.tensor.debug import CommDebugMode

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))
weight = torch.tensor([[1., 2., 3., 4.],
                       [3., 1., 2., -3.]])
x = torch.tensor([2., 1., -1., 3.])

w_rows = distribute_tensor(weight, mesh, [Shard(0)])
w_cols = distribute_tensor(weight, mesh, [Shard(1)])
x_all = distribute_tensor(x, mesh, [Replicate()])
x_cut = distribute_tensor(x, mesh, [Shard(0)])


def show(name, work):
    with CommDebugMode() as counter:          # counts the messages
        y = work()
    for r in range(2):
        if r == rank:
            print(f"{name:13} rank {rank} has {y.to_local().tolist()!s:14}",
                  f"{y.placements[0]!r:13}",
                  f"messages: {counter.get_total_counts()}", flush=True)
        dist.barrier()
    return y


show("w_rows @ x_all", lambda: w_rows @ x_all)
y = show("w_cols @ x_cut", lambda: w_cols @ x_cut)
show("2 * y", lambda: 2 * y)
show("y.relu()", lambda: y.relu())
show("w_rows @ x_cut", lambda: w_rows @ x_cut)

dist.destroy_process_group()
