import threading

lock = threading.Lock()
with lock:
    print("got it once")
    print("a second time?", lock.acquire(timeout=3))
again = threading.RLock()
with again:
    print("an RLock, a second time?", again.acquire(timeout=3))
