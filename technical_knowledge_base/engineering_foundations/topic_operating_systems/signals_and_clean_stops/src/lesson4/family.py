import os, signal, time
name = "trainer "
for w in range(2):
    if os.fork() == 0:
        name = f"worker {w}"
        break

def tell(number, frame):
    print(name, "of group", os.getpgrp(), "got signal", number, flush=True)

signal.signal(signal.SIGINT, tell)
signal.signal(signal.SIGTERM, tell)
time.sleep(4)
