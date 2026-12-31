import numpy as np

arrays = []
for number in (1, 2, 3):
    arrays.append(np.zeros(50_000_000_000, dtype=np.uint8))   # 50 GB
    print(f'array {number}: granted', flush=True)
for line in open('/proc/self/status'):
    if line.startswith(('VmSize', 'VmRSS')):
        print(line.split()[0], f'{int(line.split()[1]) * 1024 / 1e9:.2f} GB')
