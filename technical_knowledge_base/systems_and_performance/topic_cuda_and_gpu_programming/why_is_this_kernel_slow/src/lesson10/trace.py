"""Reads what nsys recorded of gaps.cu: the times of copies and kernels on the card. Prints three batches of each way, the share of the time in which a kernel runs, and the median lengths.
usage: python3 trace.py gaps.nsys-rep"""
import os, sqlite3, statistics, subprocess, sys
rep = sys.argv[1]; db = rep.replace('.nsys-rep', '.sqlite')
nsys = os.path.join(os.environ['KC'], 'tools/nsight_compute/host/target-linux-x64/nsys')
subprocess.run([nsys, 'export', '--type', 'sqlite', '--force-overwrite=true', '-o', db, rep], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
c = sqlite3.connect(db)
K = sorted(c.execute('select start, end from CUPTI_ACTIVITY_KIND_KERNEL')); C = sorted(c.execute('select start, end from CUPTI_ACTIVITY_KIND_MEMCPY'))
assert len(K) == len(C) == 220
med = lambda v: statistics.median(v) / 1000
for name, a in (('slow', 10), ('cured', 120)):
    k, m = K[a:a + 100], C[a:a + 100]; whole = k[-1][1] - m[0][0]
    print(f'{name} | kernel {med([e - s for s, e in k]):.0f} | copy {med([e - s for s, e in m]):.0f} | from kernel to next copy {med([m[i + 1][0] - k[i][1] for i in range(99)]):.0f} | kernels run {100 * sum(e - s for s, e in k) / whole:.0f} % of the time')
    print(f'{name} | average batch in the recording {whole / 100000:.0f}')
    t0 = m[40][0]
    for i in range(40, 43):
        print(f'{name} | batch {i - 39} | copy {(m[i][0] - t0) / 1000:.0f} to {(m[i][1] - t0) / 1000:.0f} | kernel {(k[i][0] - t0) / 1000:.0f} to {(k[i][1] - t0) / 1000:.0f}')
