import statistics
import time
import torch

def wait():                  # knows CUDA only
    if torch.cuda.is_available():
        torch.cuda.synchronize()

def time_ms(fn, repeats=20, warmup=3):
    for _ in range(warmup):  # the first runs do not count
        fn()
    times = []
    for _ in range(repeats):
        wait()               # nothing old is left in the queue
        start = time.perf_counter()
        fn()
        wait()               # fn's work is done
        times.append(1000 * (time.perf_counter() - start))
    return statistics.median(times), min(times), max(times)
