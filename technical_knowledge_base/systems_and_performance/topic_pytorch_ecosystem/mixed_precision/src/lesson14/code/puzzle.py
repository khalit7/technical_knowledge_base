import sys
import torch
from model import GPTConfig, get_batch, make_model, make_optimizer

dtype = getattr(torch, sys.argv[1])    # bfloat16 or float16
config = GPTConfig(d_model=1024, n_head=16, batch_size=64)
model = make_model(config, "cuda")
optimiser = make_optimizer(model)
losses = []
for step in range(300):
    x, y = get_batch(config, step, "cuda")
    with torch.autocast("cuda", dtype=dtype):  # section 4
        scores, loss = model(x, y)
    loss.backward()
    optimiser.step()
    optimiser.zero_grad()
    losses.append(loss.detach())
for a, b in ((0, 10), (100, 110), (200, 210), (290, 300)):
    mean = sum(l.item() for l in losses[a:b]) / 10
    print(f"steps {a:3} to {b - 1:3}  loss {mean:.4f}")
