from job import endless, step
from timing import time_ms

batches = endless()

def twenty():
    for _ in range(20):
        step(batches)

median, low, high = time_ms(twenty, repeats=5, warmup=1)
print(f"one step: {median / 20:.2f} ms, from {low / 20:.2f} to {high / 20:.2f}")
