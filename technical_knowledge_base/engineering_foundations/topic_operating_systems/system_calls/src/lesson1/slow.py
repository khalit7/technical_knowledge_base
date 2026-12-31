"""What strace costs: the whole of one_by_one.py without and with it, five times each, in seconds (sorted)."""
import subprocess, time
for c in (['python3', 'one_by_one.py'], ['strace', '-o', 't', 'python3', 'one_by_one.py']):
    r = []
    for _ in range(5): a = time.perf_counter(); subprocess.run(c); r.append(time.perf_counter() - a)
    print(' '.join(c), 'seconds, 5 runs:', ' '.join(f'{x:.2f}' for x in sorted(r)))
