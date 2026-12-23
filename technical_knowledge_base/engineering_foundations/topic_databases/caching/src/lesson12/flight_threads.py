import threading
from concurrent.futures import ThreadPoolExecutor

class SingleFlightThreads:
    def __init__(self):
        self.running = {}
        self.lock = threading.Lock()
        self.pool = ThreadPoolExecutor()

    def get(self, key, load):
        with self.lock:                                  # one thread at a time looks and starts
            task = self.running.get(key)
            if task is None:
                task = self.running[key] = self.pool.submit(load, key)
                task.add_done_callback(lambda _: self.running.pop(key))
        return task.result()                             # wait outside the lock
