import sys
import torch
from model import GPTConfig, get_batch, make_model, make_optimizer

dtype = getattr(torch, sys.argv[1])
config = GPTConfig(d_model=1024, n_head=16, batch_size=64)
model = make_model(config, "cuda")
optimiser = make_optimizer(model)
scaler = torch.amp.GradScaler("cuda", enabled=dtype == torch.float16)

losses = []
for step in range(300):
    x, y = get_batch(config, step, "cuda")
    with torch.autocast("cuda", dtype=dtype):
        scores, loss = model(x, y)
    scaler.scale(loss).backward()      # multiply, backward
    scaler.step(optimiser)             # divide, update or skip
    scaler.update()                    # choose the next scale
    optimiser.zero_grad()
    losses.append(loss.detach())
    if step < 3:
        print("step", step, "next scale", scaler.get_scale())
mean = sum(l.item() for l in losses[-50:]) / 50
print(f"mean loss of the last 50 steps: {mean:.4f}")
