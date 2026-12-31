import sys, time

name, size, step, pause = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
open('/proc/self/comm', 'w').write(name)         # the name that the kernel prints
kept = []
while len(kept) * step < size:                   # size and step in MB
    kept.append(bytearray(b'x') * (step * 1_000_000))
    time.sleep(pause)
print(f'{name} has its {size} MB', flush=True)
time.sleep(1000)
