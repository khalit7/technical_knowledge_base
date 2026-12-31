"""How much may be free at the end of the heap before glibc shrinks it: 100 objects of 100,000 bytes, freed from the last to the first; brk is watched by reading the heap's end in /proc/self/maps."""
import os
def end(): return next(int(l.split()[0].split('-')[1], 16) for l in open('/proc/self/maps') if '[heap]' in l)
def run(name):
    base = end(); r = [os.urandom(100_000) for i in range(100)]; top = end(); free = 0; seen = []
    while r:
        r.pop(); free += 100_048; e = end()
        if e < top: seen.append(free); top = e; free = 0
    print(f'{name}: the end moved after {seen[:4]} bytes freed, {len(seen)} times')
run('border 131,072'); x = os.urandom(1_000_000); del x; run('after a block of 1,000,000 was freed')
