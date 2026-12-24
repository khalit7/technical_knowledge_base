import torch
import torch.distributed as dist
from split import build
from model import get_batch

dist.init_process_group("gloo")
rank = dist.get_rank()
cfg, model, optimiser = build()
x, y = get_batch(cfg, 0)
scores, loss = model(x.chunk(2)[rank], y.chunk(2)[rank])
loss.backward()

squares = sum(p.grad.to_local().square().sum()    # only my part
              for p in model.parameters())
norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
print(f"rank {rank}: my part alone {squares.sqrt().item():.4f}, "
      f"all slopes {norm.item():.4f}", flush=True)

dist.destroy_process_group()
