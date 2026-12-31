import threading, time

queue = []
lock = threading.Lock()              # protects the queue
bell = threading.Condition()         # only to sleep and to wake, with a lock of its own

def loader():
    time.sleep(0.1)
    with lock:
        queue.append("batch 0")
    with bell:
        bell.notify()                # nobody is asleep yet

threading.Thread(target=loader).start()
with lock:
    empty = not queue
time.sleep(0.3)                      # the gap, made wide
if empty:
    with bell:
        woken = bell.wait(timeout=5) # without the limit: for ever
print("woken:", woken, " in the queue:", queue)
