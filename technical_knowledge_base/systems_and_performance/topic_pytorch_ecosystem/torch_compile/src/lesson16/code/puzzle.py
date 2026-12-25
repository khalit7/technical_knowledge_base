import statistics
import time
import torch
from model import GPTConfig, get_batch, make_model
from timing import wait

device = "cuda" if torch.cuda.is_available() else "cpu"
config = GPTConfig()           # batches of 8 windows

def train(name, model, steps=300):
    opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    ms, losses = [], []
    for i in range(steps):
        x, y = get_batch(config, i, device)
        wait()
        start = time.perf_counter()
        scores, loss = model(x, y)
        loss.backward()
        opt.step()
        opt.zero_grad()
        wait()
        ms.append(1000 * (time.perf_counter() - start))
        losses.append(loss.item())
    print(name)
    print(f"  step 1: {ms[0]:.0f} ms, step 2: {ms[1]:.1f} ms, "
          f"steps 101 to 300: {statistics.median(ms[100:]):.2f} ms")
    print("  losses:", " ".join(f"{loss:.4f}" for loss in losses[:5]))

train("as usual", make_model(config, device))
train("compiled", torch.compile(make_model(config, device)))
