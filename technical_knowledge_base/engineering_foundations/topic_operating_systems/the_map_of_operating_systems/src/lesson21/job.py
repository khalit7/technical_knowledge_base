import os
import torch

model = {f"layer {i}": torch.zeros(2_500_000) for i in range(10)}
step = 0
if os.path.exists("ckpt.pt"):                # go on where we stopped
    step, model = torch.load("ckpt.pt")
    print("continue from step", step, flush=True)
while True:
    step += 1
    for w in model.values():                 # the "training"
        w += 1
    torch.save((step, model), "ckpt.pt")
    print("step", step, "saved", flush=True)
