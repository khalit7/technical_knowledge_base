"""How long the three ways of writing take, in ms: a line per start, the median of 21 repeats. The loops are those of the three programs."""
import statistics, time
data = b'x' * 100_000
def one_by_one():
    with open('one.bin', 'wb', buffering=0) as f:
        for i in range(100_000): f.write(data[i:i+1])
def all_at_once():
    with open('all.bin', 'wb', buffering=0) as f: f.write(data)
def usual():
    with open('usual.bin', 'wb') as f:
        for i in range(100_000): f.write(data[i:i+1])
def loop_only():
    for i in range(100_000): data[i:i+1]
def med(f):
    r = []
    for _ in range(21):
        t = time.perf_counter(); f(); r.append((time.perf_counter() - t) * 1000)
    return statistics.median(r)
print('   '.join(f'{f.__name__} {med(f):.3f}' for f in (one_by_one, usual, all_at_once, loop_only)))
