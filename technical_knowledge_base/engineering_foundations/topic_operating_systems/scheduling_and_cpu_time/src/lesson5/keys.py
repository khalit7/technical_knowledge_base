import time
start = time.perf_counter()
for key in range(200):
    time.sleep(0.01)
clock = time.perf_counter() - start
cpu = time.process_time()
print(f"notebook  {clock:.1f} s on the clock, "
      f"{cpu:.1f} s of CPU time")
