import multiprocessing, threading, time

lock = threading.Lock()                      # one line of the log at a time

def saver_thread():                          # writes into the log, often
    while True:
        with lock:
            time.sleep(0.05)

def work(n):
    with lock:
        print("worker", n, "started", flush=True)

if __name__ == "__main__":
    multiprocessing.set_start_method("fork")
    threading.Thread(target=saver_thread, daemon=True).start()
    time.sleep(0.02)
    workers = [multiprocessing.Process(target=work, args=(n,))
               for n in range(2)]
    for w in workers:
        w.start()
    for w in workers:
        w.join()
    print("both workers are done", flush=True)
