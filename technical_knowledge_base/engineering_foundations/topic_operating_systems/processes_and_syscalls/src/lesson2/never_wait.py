import os
started = 0
while True:
    if os.fork() == 0:
        os._exit(0)
    started += 1
    print("started and ended:", started, flush=True)
