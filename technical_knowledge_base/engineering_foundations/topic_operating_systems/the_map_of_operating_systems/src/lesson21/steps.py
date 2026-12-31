import time
import torch

x = torch.randn(256, 256)
start = time.time()
for step in range(1, 10_001):
    x @ x                                    # one product of two tables
    if step % 5_000 == 0:
        print(f"step {step}, {time.time() - start:.1f} s", flush=True)
