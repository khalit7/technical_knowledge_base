import numpy as np

def spare():   # what the machine could still give, in MB
    for line in open('/proc/meminfo'):
        if line.startswith('MemAvailable'):
            return int(line.split()[1]) * 1024 / 1e6

kept = []
for step in range(1, 1001):
    batch = np.ones(10_000_000, dtype=np.uint8)   # 10 MB
    kept.append(batch)                            # for a plot later
    if step % 10 == 0:
        print(f'step {step}: the machine has {spare():,.0f} MB to spare',
              flush=True)
