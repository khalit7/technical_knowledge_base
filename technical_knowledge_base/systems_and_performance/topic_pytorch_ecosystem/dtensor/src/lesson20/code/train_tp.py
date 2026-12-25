import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor import DTensor
from torch.distributed.tensor.parallel import (
    ColwiseParallel, RowwiseParallel, parallelize_module)
from model import GPTConfig, get_batch, make_model, make_optimizer

dist.init_process_group("gloo")
rank = dist.get_rank()
mesh = init_device_mesh("cpu", (2,))
cfg = GPTConfig()
model = make_model(cfg)                           # same seed on both
for block in model.blocks:
    parallelize_module(block.mlp, mesh, {
        "fc": ColwiseParallel(),                  # cut the results
        "proj": RowwiseParallel()})               # cut the inputs
optimiser = make_optimizer(model)                 # after the split


def here(p):                                      # this rank's slice
    return p.to_local() if isinstance(p, DTensor) else p


if rank == 0:
    for name in ("fc", "proj"):
        w = getattr(model.blocks[0].mlp, name).weight
        print(f"{name}.weight {tuple(w.shape)}, here "
              f"{tuple(here(w).shape)}, {w.placements[0]!r}")
    held = sum(here(p).numel() for p in model.parameters())
    print(f"numbers held: {held:,}")

for step in range(3):
    x, y = get_batch(cfg, step)                   # the same on both
    scores, loss = model(x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    if rank == 0:
        print(f"step {step}: loss {loss.item():.4f}", flush=True)

dist.destroy_process_group()
