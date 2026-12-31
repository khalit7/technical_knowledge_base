import queue, threading, time

places = queue.Queue(maxsize=2)

def loader():
    for i in range(7):
        time.sleep(0.03)             # makes a batch
        places.put(i)                # sleeps while the queue is full
    places.put(None)                 # "that was the last one"

start = time.time()
threading.Thread(target=loader).start()
while (batch := places.get()) is not None:   # sleeps while it is empty
    time.sleep(0.07)                 # a training step
print(f"done after {time.time() - start:.2f} s")
