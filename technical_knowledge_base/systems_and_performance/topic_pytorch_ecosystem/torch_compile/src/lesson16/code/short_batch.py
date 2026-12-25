import time
import torch
from model import GPTConfig, get_batch, make_model
from timing import wait

config = GPTConfig(batch_size=64)
model = make_model(config, "cuda")
opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
fast = torch.compile(model)

def step(x, y):
    wait()
    start = time.perf_counter()
    fast(x, y)[1].backward()
    opt.step()
    opt.zero_grad()
    wait()
    return 1000 * (time.perf_counter() - start)

step(*get_batch(config, 0, "cuda"))
for epoch in 1, 2, 3:          # 15 full batches, then one of 40
    full = [step(*get_batch(config, i, "cuda")) for i in range(15)]
    x, y = get_batch(config, 15, "cuda")
    print(f"epoch {epoch}: full batches {sorted(full)[7]:.1f} ms, the last one {step(x[:40], y[:40]):,.1f} ms")
print(f"a batch of 1: {step(x[:1], y[:1]):,.1f} ms")
