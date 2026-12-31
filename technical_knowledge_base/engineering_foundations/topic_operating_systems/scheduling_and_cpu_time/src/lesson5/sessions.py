"""Two busy programs on one CPU, the second nicer by MORE, started in one session, then in two (setsid): does nice still count? usage: sessions.py CPU MORE"""
import os, sys, time
cpu, more = map(int, sys.argv[1:3]); S = 4
print('kernel', os.uname().release.split('-')[0], 'sched_autogroup_enabled', open('/proc/sys/kernel/sched_autogroup_enabled').read().strip())
for own in (0, 1, 0, 1):
    r, w = os.pipe(); go = time.monotonic() + .3; base = os.nice(0)
    for name, n in (('a', 0), ('b', more)):
        if os.fork() == 0:
            if own: os.setsid()
            os.sched_setaffinity(0, {cpu}); os.nice(n); time.sleep(go - time.monotonic()); c = time.process_time()
            while time.monotonic() < go + S: pass
            os.write(w, f'{name} {time.process_time() - c:.3f}\n'.encode()); os._exit(0)
    os.close(w); os.wait(); os.wait(); d = dict(l.split() for l in os.read(r, 999).decode().split('\n') if l); os.close(r); a, b = float(d['a']), float(d['b'])
    print(f'{"two sessions" if own else "one session":12} nice {base}: {100 * a / (a + b):.1f}%   nice {base + more}: {100 * b / (a + b):.1f}%')
