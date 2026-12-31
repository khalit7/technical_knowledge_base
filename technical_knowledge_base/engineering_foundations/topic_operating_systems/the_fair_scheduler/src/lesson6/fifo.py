"""Trainer and evaluator, both endless loops on one CPU for 10 s; the trainer gets the real-time priority given (0 = ordinary). usage: fifo.py CPU PRIORITY   (root; only in the lab's virtual machine)"""
import os, sys, time
os.sched_setaffinity(0, {int(sys.argv[1])}); prio = int(sys.argv[2]); go = time.monotonic() + .3
for name in ('trainer', 'evaluator'):
    if os.fork() == 0:
        if prio and name == 'trainer': os.sched_setscheduler(0, os.SCHED_FIFO, os.sched_param(prio))
        time.sleep(max(0, go - time.monotonic())); c = time.process_time(); last = time.monotonic(); gap = 0
        while (now := time.monotonic()) < go + 10: gap = max(gap, now - last); last = now
        c = time.process_time() - c; time.sleep(.2 if name == 'evaluator' else .1); print(f'{name:9} {c:.2f} s of CPU time, longest time without the CPU {1000 * gap:.0f} ms', flush=True); os._exit(0)
os.wait(); os.wait()
