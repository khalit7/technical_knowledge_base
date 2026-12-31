"""Section 8: how many CPUs do one and two threads keep busy at once? CPU time divided by time on the clock. Every thread does the whole work once;  python3 cpus.py"""
import sys, threading, time, hashlib
def loop():
    x = 0
    for i in range(30_000_000): x += i
data = bytes(200_000_000)
def digest():
    for _ in range(5): hashlib.sha256(data).digest()
def wait(): time.sleep(1)
works = [("a Python loop", loop), ("hashing 200 MB", digest), ("sleeping 1 s", wait)]
try:
    import numpy as np
    a = np.random.rand(1000, 1000)
    def sort():
        for _ in range(160): np.sort(a, axis=1)
    works.insert(1, ("NumPy sorting", sort))
except ImportError: pass   # the lab's free-threaded Python has no NumPy
print(sys.version.split()[0], "GIL" if getattr(sys, "_is_gil_enabled", lambda: True)() else "no GIL")
for name, f in works:
    for n in (1, 2):
        t = [threading.Thread(target=f) for _ in range(n)]; w, c = time.perf_counter(), time.process_time()
        for x in t: x.start()
        for x in t: x.join()
        w, c = time.perf_counter() - w, time.process_time() - c
        print(f"{name:18} {n} thread(s): {w:.2f} s on the clock, {c:.2f} s CPU time, {c / w:.2f} CPUs busy")
