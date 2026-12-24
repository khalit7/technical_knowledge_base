from datetime import timedelta
import torch
import torch.distributed as dist
from split import build, one_step
from model import get_batch

dist.init_process_group("gloo", timeout=timedelta(seconds=5))
rank = dist.get_rank()
cfg, model, optimiser = build()

if rank == 0:                              # wrong: only one rank calls
    with torch.no_grad():
        scores, loss = model(*get_batch(cfg, 99))
    print(f"rank 0: validation loss {loss.item():.4f}", flush=True)
for step in range(3):
    one_step(cfg, model, optimiser, step)
    print(f"rank {rank}: step {step} done", flush=True)
