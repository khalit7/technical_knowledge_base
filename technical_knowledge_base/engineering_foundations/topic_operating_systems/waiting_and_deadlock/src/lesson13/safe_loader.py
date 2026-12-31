import queue, threading, time

places = queue.Queue(maxsize=2)

def loader():
    try:
        places.put("batch 0")
        raise ValueError("row 17 is broken")
        places.put("batch 1")
    except Exception as error:
        places.put(error)                    # the last message

threading.Thread(target=loader).start()
for step in range(2):
    time.sleep(0.07)
    batch = places.get(timeout=60)
    if isinstance(batch, Exception):
        raise batch                          # now the trainer ends too
    print("got", batch, flush=True)
