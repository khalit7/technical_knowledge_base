import os, time, statistics as st
line = b'x' * 99 + b'\n'
f = open('/work/line.log', 'wb', buffering=0)
w, s = [], []
for _ in range(100):
    a = time.perf_counter(); f.write(line); b = time.perf_counter(); os.fsync(f.fileno()); c = time.perf_counter()
    w.append(b - a); s.append(c - b)
q = lambda v: ' '.join(f'{1e6 * x:,.0f}' for x in (min(v), st.median(v), sorted(v)[90], max(v)))
print('microseconds (min, median, 90%, max): write', q(w), '; fsync', q(s)); os.remove('/work/line.log')
