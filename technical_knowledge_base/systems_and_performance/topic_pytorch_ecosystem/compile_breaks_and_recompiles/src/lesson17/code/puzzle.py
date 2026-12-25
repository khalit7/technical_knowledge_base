import statistics
import time
import torch
from model import GPTConfig, get_batch, make_model
from timing import wait
from watched import Block

device = "cuda" if torch.cuda.is_available() else "cpu"
config = GPTConfig()                       # batches of 8 windows

def prepare(wrap):
    model = make_model(config, device)
    opt = torch.optim.AdamW(model.parameters(), lr=6e-4)
    return wrap(model), opt, []

trained = {"as usual": prepare(lambda model: model),
           "compiled": prepare(torch.compile)}

for i in range(300):
    Block.fade = min(1.0, (i + 1) / 100)   # attention fades in, 100 steps
    x, y = get_batch(config, i, device)
    for model, opt, ms in trained.values():
        wait()
        start = time.perf_counter()
        scores, loss = model(x, y)
        loss.backward()
        opt.step()
        opt.zero_grad()
        wait()
        ms.append(1000 * (time.perf_counter() - start))

for name, (model, opt, ms) in trained.items():
    print(f"{name}: steps 1 and 2: {ms[0]:.0f} and {ms[1]:.0f} ms, "
          f"steps 101 to 300: {statistics.median(ms[100:]):.2f} ms")
