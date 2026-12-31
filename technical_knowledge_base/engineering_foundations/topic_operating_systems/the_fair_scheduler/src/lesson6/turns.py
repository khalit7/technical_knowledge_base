"""Busy programs on one CPU for 6 s: CPU time and how often each was switched out by force. usage: turns.py CPU NICE NICE ..."""
import os, sys, time
os.sched_setaffinity(0, {int(sys.argv[1])}); go = time.monotonic() + .3
forced = lambda: int(open('/proc/self/status').read().split('nonvoluntary_ctxt_switches:')[1].split()[0])
for i, n in enumerate(map(int, sys.argv[2:])):
    if os.fork() == 0:
        os.nice(n); time.sleep(go - time.monotonic()); c, f = time.process_time(), forced()
        while time.monotonic() < go + 6: pass
        c, f = time.process_time() - c, forced() - f; time.sleep(.05 * i + .3); print(f'  program {i + 1}, nice {n:2}: {c:.2f} s, switched out {f} times, {1000 * c / f:.2f} ms per turn', flush=True); os._exit(0)
for _ in sys.argv[2:]: os.wait()
