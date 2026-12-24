import time
import torch

a = torch.randn(8192, 8192, device="cuda")
now = lambda: 1000 * time.perf_counter()  # the clock, in ms

for attempt in range(3):                  # the third one counts
    torch.cuda.synchronize()
    start = now()
    b = a @ a
    t1 = now() - start
    c = b @ a                             # needs b
    t2 = now() - start
    d = c @ a                             # needs c
    t3 = now() - start
    torch.cuda.synchronize()              # until all is done
    t4 = now() - start
print(f"{t1:.3f}  {t2:.3f}  {t3:.3f}  and then {t4:.1f} ms")
