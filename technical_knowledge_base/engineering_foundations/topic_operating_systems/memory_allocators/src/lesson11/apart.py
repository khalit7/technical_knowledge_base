"""20,000 results that stay and 180,000 records that do not: made in turn, the results first, or the results written into one array.  python3 apart.py turn|first|array"""
import os, sys

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

how = sys.argv[1]; start = resident(); work = []
keep = bytearray(20_000_000) if how == 'array' else [os.urandom(1000) for i in range(20_000)] if how == 'first' else []
for i in range(20_000):
    work += [os.urandom(1000) for j in range(9)]
    if how == 'turn': keep.append(os.urandom(1000))
    if how == 'array': keep[i * 1000:(i + 1) * 1000] = os.urandom(1000)
full = resident() - start
del work
print(f'{how}: full {full:.0f} MB, the 180,000 freed {resident() - start:.0f} MB')
