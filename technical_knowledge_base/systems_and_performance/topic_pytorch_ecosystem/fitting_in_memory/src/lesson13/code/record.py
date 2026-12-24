import torch
from fit import build, step

model, opt, x, y = build()
step(model, opt, x, y)                         # not recorded

torch.cuda.memory._record_memory_history()     # from here on
step(model, opt, x, y)
torch.cuda.memory._dump_snapshot("step.pickle")
torch.cuda.memory._record_memory_history(enabled=None)   # stop
