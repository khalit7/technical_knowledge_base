import os, sys, time
start = time.monotonic() + 0.2
for word in sys.argv[1:]:
    name, nice, sleep = word.split(":")
    if os.fork() == 0:                  # one child for each word
        os.nice(int(nice))
        time.sleep(start + float(sleep) - time.monotonic())
        before = time.process_time()
        while time.monotonic() < start + 6:
            pass                        # compute until second 6
        got = time.process_time() - before
        print(f"{name:9} {got:.2f} s of CPU time", flush=True)
        os._exit(0)
for word in sys.argv[1:]:
    os.wait()
