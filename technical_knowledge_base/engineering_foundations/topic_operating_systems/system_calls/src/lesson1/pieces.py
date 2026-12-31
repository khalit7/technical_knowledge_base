"""100,000 bytes in pieces of different sizes: calls (from strace) and time in ms (median of 21 repeats). A line per size and start."""
import statistics, sys, time
data = b'x' * 100_000
def write(size):
    with open('pieces.bin', 'wb', buffering=0) as f:
        for i in range(0, 100_000, size): f.write(data[i:i+size])
size = int(sys.argv[1])
if len(sys.argv) > 2: write(size); raise SystemExit
r = []
for _ in range(21):
    t = time.perf_counter(); write(size); r.append((time.perf_counter() - t) * 1000)
print(size, f'{statistics.median(r):.3f}')
