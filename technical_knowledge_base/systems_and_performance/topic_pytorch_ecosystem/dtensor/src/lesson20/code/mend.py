import sys
from datetime import timedelta
import torch
import torch.distributed as dist
from torch.distributed.device_mesh import init_device_mesh
from torch.distributed.tensor.parallel import (
    ColwiseParallel, RowwiseParallel, parallelize_module)
from model import GPTConfig, get_batch, make_model, make_optimizer

mended = int(sys.argv[1])                         # 0 to 3 repairs
dist.init_process_group("gloo", timeout=timedelta(seconds=5))
rank = dist.get_rank()
cfg = GPTConfig()
model = make_model(cfg)
if mended < 1:
    optimiser = make_optimizer(model)
for block in model.blocks:                        # share every MLP
    parallelize_module(block.mlp, init_device_mesh("cpu", (2,)), {
        "fc": ColwiseParallel(), "proj": RowwiseParallel()})
if mended >= 1:
    optimiser = make_optimizer(model)

for step in range(3):
    x, y = get_batch(cfg, step)
    if mended < 2:
        x, y = x.chunk(2)[rank], y.chunk(2)[rank]
    scores, loss = model(x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    print(f"rank {rank}, step {step}: loss {loss.item():.4f}", flush=True)

if mended >= 3 or rank == 0:                      # loss on new text
    with torch.no_grad():
        loss = model(*get_batch(cfg, 99))[1]
    print(f"rank {rank}, new text: loss {loss.item():.4f}", flush=True)

dist.destroy_process_group()
