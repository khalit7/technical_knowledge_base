import time
import torch

a = torch.randn(8192, 8192, device="cuda")
for _ in range(3):
    b = a @ a             # not timed; section 3 says why
torch.cuda.synchronize()

start = time.perf_counter()
b = a @ a
print(f"timer 1: {1000 * (time.perf_counter() - start):6.3f} ms")

torch.cuda.synchronize()  # the extra line, before timer 2
start = time.perf_counter()
b = a @ a
torch.cuda.synchronize()  # ... and before it is read
print(f"timer 2: {1000 * (time.perf_counter() - start):6.3f} ms")
