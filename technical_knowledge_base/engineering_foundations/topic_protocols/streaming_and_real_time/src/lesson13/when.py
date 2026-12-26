import sys, time
start = time.perf_counter()
for line in sys.stdin:
    if line.startswith("data:"):
        ms = (time.perf_counter() - start) * 1000
        print(f"{ms:5.0f} ms  {line}", end="", flush=True)
