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
    with open("ckpt.pt.tmp", "wb") as f:
        torch.save((step, model), f)
        f.flush()
        os.fsync(f.fileno())
    os.rename("ckpt.pt.tmp", "ckpt.pt")
    folder = os.open(".", os.O_RDONLY)
    os.fsync(folder)
    os.close(folder)
    print("step", step, "saved", flush=True)
