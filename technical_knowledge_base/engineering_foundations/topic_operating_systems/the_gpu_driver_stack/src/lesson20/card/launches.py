"""Lesson 20: which lines enter the kernel? Run under strace; every phase begins with a write of "MARK name", so that the trace can be cut there."""
import os, sys, time
import torch
fd = os.open("/dev/null", os.O_WRONLY)
last = [None, 0.0]
def phase(name):
    now = time.perf_counter()
    if last[0]: print(f"{last[0]:<14} {(now - last[1]) * 1e6:12.1f} us")
    os.write(fd, b"MARK " + name.encode()); last[:] = [name, time.perf_counter()]
phase("first_contact"); x = torch.empty(1000, device="cuda")
phase("first_launch"); x.fill_(1.0)
phase("first_mul"); x.mul_(1.0)
phase("first_wait"); torch.cuda.synchronize()
for n in (10, 1000, 10000) * 2:                       # the second round shows whether anything was only a first time
    phase(f"launch_{n}")
    for _ in range(n): x.mul_(1.0)
    phase(f"wait_{n}"); torch.cuda.synchronize()
MB = 1 << 20
phase("grow_20")                                       # each round larger than all before
for i in range(1, 21): y = None; y = torch.empty(i * 32 * MB, dtype=torch.uint8, device="cuda")
phase("same_20")                                       # each round the same size
for i in range(1, 21): y = None; y = torch.empty(20 * 32 * MB, dtype=torch.uint8, device="cuda")
phase("item"); v = x[0].item()
phase("end"); print("value", v, "| torch", torch.__version__, "|", torch.cuda.get_device_name(0)); sys.stdout.flush(); os._exit(0)
