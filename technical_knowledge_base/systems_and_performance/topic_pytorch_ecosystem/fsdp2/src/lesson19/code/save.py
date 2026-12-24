import torch
import torch.distributed as dist
import torch.distributed.checkpoint as dcp
from torch.distributed.checkpoint.state_dict import get_state_dict
from split import build, one_step              # split.py

dist.init_process_group("gloo")
cfg, model, optimiser = build()
for step in range(2):
    one_step(cfg, model, optimiser, step)

numbers, memory = get_state_dict(model, optimiser)
dcp.save({"model": numbers, "optimiser": memory, "step": 2},
         checkpoint_id="ckpt")                 # a folder; every rank calls
for step in (2, 3):                            # go on training
    loss = one_step(cfg, model, optimiser, step)
    if dist.get_rank() == 0:
        print(f"step {step}: loss {loss:.6f}", flush=True)

dist.destroy_process_group()
