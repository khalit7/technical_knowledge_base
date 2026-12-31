import threading, time

queue = []
looks = 0
changed = threading.Condition()      # a lock, and a place to sleep

def loader():
    time.sleep(1)                    # makes a batch
    with changed:
        queue.append("batch 0")
        changed.notify()             # wakes one sleeper

threading.Thread(target=loader).start()
with changed:
    while not queue:
        looks += 1
        changed.wait()               # gives the lock back and sleeps
    batch = queue.pop(0)
print(f"looks: {looks:,}   CPU time: {time.process_time():.2f} s")
