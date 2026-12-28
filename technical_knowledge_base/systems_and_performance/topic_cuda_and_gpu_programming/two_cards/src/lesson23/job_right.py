import faulthandler
import os
from datetime import timedelta
import torch
import torch.distributed as dist

faulthandler.dump_traceback_later(5)          # where are you after 5 s?
rank = int(os.environ["RANK"])
torch.cuda.set_device(rank)
dist.init_process_group("nccl", timeout=timedelta(seconds=8))
i = torch.arange(1., 1001, device="cuda")     # 1 to 1,000

for step in range(10):
    slopes = i * (step + 1) * (1 + rank)      # card 1 brings twice as much
    dist.all_reduce(slopes)
    if step % 4 == 3:                         # both cards
        loss = torch.tensor([0.5], device="cuda")
        dist.all_reduce(loss)
        if rank == 0:                         # one card prints
            print("mean loss", loss.item() / 2, flush=True)
    torch.cuda.synchronize()                  # wait for the card
    right = (slopes == 3 * i * (step + 1)).sum().item()
    print(f"card {rank}, step {step}: {right} right", flush=True)
