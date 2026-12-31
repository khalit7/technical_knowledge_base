"""The puzzle's records under one allocator (LD_PRELOAD chooses it).  python3 other.py <keep every n-th, 0: none> <mixed|asleep>
Prints MB above the start: all there, at the moment of freeing, and 4 and 12 s later. "mixed": ten times a second the program makes 500 objects of 600 to 20,600 bytes and drops them together. "asleep": it does nothing."""
import os, sys, time

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

def batch():
    b = [os.urandom(600 + j * 37 % 20_000) for j in range(500)]

every, mode = int(sys.argv[1]), sys.argv[2]
batch(); start = resident(); out = []
records = [os.urandom(1000) for i in range(200_000)]; out.append(resident() - start)
records = records[::every] if every else []; out.append(resident() - start)
freed = time.time()
for seconds in (4, 12):
    while time.time() < freed + seconds:
        if mode == 'mixed': batch()
        time.sleep(.1)
    out.append(resident() - start)
print(mode, every, *[f'{x:.0f}' for x in out])
