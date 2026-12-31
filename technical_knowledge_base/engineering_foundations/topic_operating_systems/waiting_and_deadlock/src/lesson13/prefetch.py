import threading, time

queue = []
PLACES = 2
changed = threading.Condition()
sleeps = {"loader": 0, "trainer": 0}

def put(batch):
    with changed:
        while len(queue) == PLACES:  # full: sleep
            sleeps["loader"] += 1
            changed.wait()
        queue.append(batch)
        changed.notify()

def get():
    with changed:
        while not queue:             # empty: sleep
            sleeps["trainer"] += 1
            changed.wait()
        batch = queue.pop(0)
        changed.notify()
        return batch

def loader():
    for i in range(7):
        time.sleep(0.03)             # makes a batch
        put(i)

start = time.time()
threading.Thread(target=loader).start()
for i in range(7):
    batch = get()
    time.sleep(0.07)                 # a training step
print(f"done after {time.time() - start:.2f} s; sleeps: {sleeps}")
