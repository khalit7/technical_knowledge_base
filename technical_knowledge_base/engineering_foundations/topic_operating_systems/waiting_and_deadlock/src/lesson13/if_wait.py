import threading, time

queue = []
changed = threading.Condition()

def consumer():
    while True:
        with changed:
            if not queue:            # WRONG: must be while
                changed.wait()
            queue.pop(0)

for name in ("consumer 1", "consumer 2"):
    threading.Thread(target=consumer, name=name, daemon=True).start()
for i in range(10_000):
    with changed:
        queue.append(i)
        changed.notify()
    if i % 2: time.sleep(0.0001)
