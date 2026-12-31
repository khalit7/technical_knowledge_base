import queue, threading, time

places = queue.Queue(maxsize=2)

def loader():
    places.put("batch 0")
    raise ValueError("row 17 is broken")     # an error in the data
    places.put("batch 1")

threading.Thread(target=loader).start()
for step in range(2):
    time.sleep(0.07)                         # a training step
    batch = places.get()
    print("got", batch, flush=True)
