import torch.distributed as dist
import torch.distributed.checkpoint as dcp
from torch.distributed.checkpoint.state_dict import (get_state_dict,
                                                     set_state_dict)
from split import build, one_step

dist.init_process_group("gloo")
rank = dist.get_rank()
cfg, model, optimiser = build()                # a new model, split anew

numbers, memory = get_state_dict(model, optimiser)
saved = {"model": numbers, "optimiser": memory, "step": 0}
dcp.load(saved, checkpoint_id="ckpt")          # writes into these tensors
set_state_dict(model, optimiser, model_state_dict=saved["model"],
               optim_state_dict=saved["optimiser"])

for step in range(saved["step"], saved["step"] + 2):
    loss = one_step(cfg, model, optimiser, step)
    if rank == 0:
        print(f"step {step}: loss {loss:.6f}", flush=True)

dist.destroy_process_group()
