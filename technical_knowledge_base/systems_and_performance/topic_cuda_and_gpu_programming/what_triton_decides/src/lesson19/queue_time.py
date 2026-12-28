# the time of one launch, in µs, with the queue never empty and the card warm
import time
import torch

def time_us(launch, in_a_row=1):
    ahead = torch.zeros(1 << 27, device="cuda")      # adding 1 to it takes long
    end = time.time() + 0.6                          # 0.6 s of steady work first
    while time.time() < end:
        for _ in range(8):
            launch()
        torch.cuda.synchronize()
    times = []
    for _ in range(21):
        before = torch.cuda.Event(enable_timing=True)
        after = torch.cuda.Event(enable_timing=True)
        ahead.add_(1)                                # the queue is busy with this
        before.record()
        for _ in range(in_a_row):
            launch()
        after.record()
        after.synchronize()
        times.append(before.elapsed_time(after) * 1000 / in_a_row)
    return sorted(times)[10]                         # the middle of 21
