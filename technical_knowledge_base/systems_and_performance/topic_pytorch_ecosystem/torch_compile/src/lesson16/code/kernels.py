import torch
from torch.profiler import profile
from model import GPTConfig, get_batch, make_model
from timing import wait

config = GPTConfig()
x, y = get_batch(config, 0, "cuda")

def kernels(work):             # how many pieces of work go to the card?
    with profile() as prof:
        result = work()
        wait()
    return result, sum(e.count for e in prof.key_averages() if "LaunchKernel" in e.key)

for name in ["as usual", "compiled"]:
    model = make_model(config, "cuda")
    if name == "compiled":
        model = torch.compile(model)
    for _ in range(3):         # warm up, and compile
        model(x, y)[1].backward()
        model.zero_grad()
    (scores, loss), there = kernels(lambda: model(x, y))
    _, back = kernels(loss.backward)
    print(f"{name}: {there} kernels forward, {back} backward")
