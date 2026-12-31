# Section 4: thread 1 takes the lock, thread 2 does not. WRONG on purpose.
import threading
line, steps, lock = "1", 0, threading.Lock()
def with_lock():
    global steps
    for i in range(1_000_000):
        with lock: steps += int(line)
def without():
    global steps
    for i in range(1_000_000): steps += int(line)
for _ in range(5):
    steps = 0; t = [threading.Thread(target=f) for f in (with_lock, without)]
    for x in t: x.start()
    for x in t: x.join()
    print(f"{steps:,}")
