"""Writes 10,240,000 bytes into a new file and looks every 0.1 s when they reach the disk."""
import time
w = lambda: int(open('/sys/block/vdb/stat').read().split()[6]) * 512
b = w(); f = open('late.bin', 'wb', buffering=0); t = time.perf_counter(); f.write(bytes(10_240_000)); f.close(); t0 = time.perf_counter(); first = None
while time.perf_counter() - t0 < 45:
    n = w() - b
    if n >= 10_240_000: break
    time.sleep(.1)
print(f'write took {1000 * (t0 - t):.0f} ms; all on the disk after {time.perf_counter() - t0:.1f} s', flush=True)
