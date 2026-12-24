import torch
from fit import build, step

total = torch.cuda.get_device_properties(0).total_memory
torch.cuda.set_per_process_memory_fraction(300e6 / total)  # 300 MB

model, opt, x, y = build(batch_size=64)
step(model, opt, x, y)
