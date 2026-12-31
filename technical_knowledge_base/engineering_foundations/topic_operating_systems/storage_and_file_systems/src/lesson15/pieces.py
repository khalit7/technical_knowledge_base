import sys, time

def waiting():     # bytes in memory that the disk does not have yet
    total = 0
    for line in open('/proc/meminfo'):
        if line.startswith(('Dirty', 'Writeback:')):
            total += int(line.split()[1]) * 1024
    return total

piece, begin = bytes(10_000_000), time.perf_counter()
with open('big_save.bin', 'wb', buffering=0) as f:
    for n in range(1, int(sys.argv[1]) + 1):
        start = time.perf_counter()
        f.write(piece)
        now = time.perf_counter()
        print(f'piece {n:2}: {now - start:7.3f} s   at {now - begin:5.1f} s'
              f'   waiting in memory {waiting() / 1e6:4.0f} MB')
