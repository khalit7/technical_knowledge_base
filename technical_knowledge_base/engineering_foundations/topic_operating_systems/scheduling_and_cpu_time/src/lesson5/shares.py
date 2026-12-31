"""Two busy programs on one CPU for 5 s, the evaluator with a nice number. usage: shares.py CPU NICE..."""
import os, sys, time
cpu = int(sys.argv[1]); S = 5
for nice in map(int, sys.argv[2:]):
    r, w = os.pipe(); go = time.monotonic() + .3
    for name, n in (('trainer', 0), ('evaluator', nice)):
        if os.fork() == 0:
            os.sched_setaffinity(0, {cpu}); os.nice(n); time.sleep(go - time.monotonic()); c = time.process_time()
            while time.monotonic() < go + S: pass
            os.write(w, f'{name} {time.process_time() - c:.3f}\n'.encode()); os._exit(0)
    os.close(w); os.wait(); os.wait(); d = dict(l.split() for l in os.read(r, 999).decode().split('\n') if l); os.close(r); a, b = float(d['trainer']), float(d['evaluator'])
    print(f'nice 0 and nice {nice:2}: trainer {a:.2f} s, evaluator {b:.2f} s = {100 * a / (a + b):.1f}% and {100 * b / (a + b):.1f}%, ratio {a / b:.2f}')
