import torch
from fit import build, step

def show(what):    # now, and the highest since the last call
    now = torch.cuda.memory_allocated() / 1e6
    top = torch.cuda.max_memory_allocated() / 1e6
    print(f"{what:16}{now:8.1f}{top:10.1f}")
    torch.cuda.reset_peak_memory_stats()

model, opt, x, y = build()
step(model, opt, x, y)           # AdamW's memory exists from now on
torch.cuda.reset_peak_memory_stats()

print("in MB             after   highest")
show("before the step")
scores, loss = model(x, y)
show("forward")
loss.backward()
show("backward")
del scores, loss
opt.step()
show("update")
opt.zero_grad()
show("clear")
