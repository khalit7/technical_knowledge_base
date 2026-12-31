import ctypes, sys

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

start = resident()
names = [f'/data/shard_{i % 1000:04d}/sample_{i:08d}.jpg'
         for i in range(1_000_000)]
print(f'1,000,000 names     +{resident() - start:3.0f} MB')
names = names[::10_000]
print(f'{len(names)} names kept      +{resident() - start:3.0f} MB')
ctypes.CDLL(None).malloc_trim(0)
print(f'after malloc_trim   +{resident() - start:3.0f} MB')
names = []
print(f'none kept           +{resident() - start:3.0f} MB')
