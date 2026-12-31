import sys, time
start = time.perf_counter()
for i in range(200_000_000):
    pass
clock = time.perf_counter() - start
cpu = time.process_time()
print(f"{sys.argv[1]:9} {clock:.1f} s on the clock, "
      f"{cpu:.1f} s of CPU time")
