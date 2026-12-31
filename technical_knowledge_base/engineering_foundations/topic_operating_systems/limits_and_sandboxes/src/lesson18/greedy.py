# greedy.py: the three greedy attempts of generated.py, alone
import os, subprocess, sys, time

code = subprocess.run([sys.executable, "-c", "b'x' * 1_000_000_000"]).returncode
print("1,000 MB in a second process: ended by signal", -code, flush=True)

started = []
try:
    for _ in range(200): started.append(subprocess.Popen(["sleep", "60"]))
except OSError as e:
    print(len(started), "started, then:", e, flush=True)
for p in started: p.kill(); p.wait()

count = "import time; end = time.time() + 1\nwhile time.time() < end: pass"
before, start = os.times(), time.time()
for p in [subprocess.Popen([sys.executable, "-c", count]) for _ in range(4)]: p.wait()
print(f"4 loops: used {(os.times().children_user - before.children_user) / (time.time() - start):.1f} CPUs", flush=True)
