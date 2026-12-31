"""Two endless loops on one CPU for 5 s, nice 0 and nice NICE: how many turns does each get, and how long is one? (third number of schedstat: how often it was put on a CPU) usage: turns.py CPU NICE..."""
import os, signal, sys, time
cpu = int(sys.argv[1]); S = lambda p: list(map(int, open(f'/proc/{p}/schedstat').read().split()))
for nice in map(int, sys.argv[2:]):
    P = []
    for n in (0, nice):
        p = os.fork()
        if not p:
            os.sched_setaffinity(0, {cpu}); os.nice(n)
            while True: pass
        P.append(p)
    time.sleep(.5); a = [S(p) for p in P]; time.sleep(5); b = [S(p) for p in P]
    for p in P: os.kill(p, signal.SIGKILL); os.waitpid(p, 0)
    for n, x, y in zip((0, nice), a, b): ran, k = (y[0] - x[0]) / 1e6, y[2] - x[2]; print(f'against nice {nice:2}: nice {n:2} ran {ran:6.0f} ms in {k:4} turns, {ran / k:5.1f} ms per turn')
