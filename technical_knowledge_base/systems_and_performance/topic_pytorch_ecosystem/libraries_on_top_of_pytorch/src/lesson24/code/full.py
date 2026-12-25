from contextlib import nullcontext
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.optim.lr_scheduler import LambdaLR
from gpt import GPT
from page import batch, chars, loss_of, optimiser_for

dist.init_process_group("gloo")                      # 8
rank, world = dist.get_rank(), dist.get_world_size()  # 8
device = "cpu"                                       # 2
torch.manual_seed(0)
model = GPT(len(chars)).to(device)                   # 2
ddp = DDP(model)                                     # 8
optimiser = optimiser_for(model)                     # 7
# LambdaLR: at each plan.step(), the full step size times grow
grow = lambda step: min(1, (step + 1) / 10)          # 7
plan = LambdaLR(optimiser, grow)                     # 7

for step in range(60):
    x, y = batch(step)                               # 1
    x, y = x.to(device), y.to(device)                # 2
    total = 0                                        # 9
    mine = [0, 2, 4, 6][rank::world]                 # 5, 8
    for i in mine:                                   # 5
        a, b = x[i:i + 2], y[i:i + 2]                # 5
        # nullcontext: a with that does nothing (the last piece)
        wait = ddp.no_sync() if i != mine[-1] else nullcontext()  # 8
        with wait:                                   # 8
            with torch.autocast(device, torch.bfloat16):   # 4
                loss = loss_of(ddp, a, b)            # 3
            (loss / len(mine)).backward()            # 3, 5
        total += loss.detach() / len(mine)           # 9
    params = model.parameters()                      # 6
    torch.nn.utils.clip_grad_norm_(params, 1.0)      # 6
    optimiser.step()                                 # 7
    plan.step()                                      # 7
    optimiser.zero_grad()                            # 7
    if step % 20 == 19:                              # 9, 10
        dist.all_reduce(total)                       # 9
        if rank == 0:                                # 9, 10
            total = total.item() / world             # 9
            print(f"step {step}  loss {total:.5f}")  # 9
            state = {"model": model.state_dict(),    # 10
                     "optimiser": optimiser.state_dict(),  # 10
                     "plan": plan.state_dict(), "step": step}  # 10
            torch.save(state, "new.pt")              # 10

dist.destroy_process_group()                         # 8
