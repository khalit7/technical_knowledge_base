import sys, time

start = time.perf_counter()
for line in iter(sys.stdin.readline, ""):
    if line.strip(): print(f"{time.perf_counter() - start:5.1f} s  {line}", end="", flush=True)
