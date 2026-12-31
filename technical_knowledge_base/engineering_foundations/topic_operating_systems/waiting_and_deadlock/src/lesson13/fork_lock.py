import multiprocessing, sys, threading, time

lock = threading.Lock()

def saver_thread():
    with lock:
        time.sleep(1)                 # saves something

def work():
    print("worker 0 wants the lock", flush=True)
    with lock:
        print("worker 0 has the lock", flush=True)

if __name__ == "__main__":
    multiprocessing.set_start_method(sys.argv[1])
    threading.Thread(target=saver_thread).start()
    time.sleep(0.1)                   # now the saver thread holds it
    worker = multiprocessing.Process(target=work)
    worker.start()
    time.sleep(5)
    print("trainer: is the lock taken?", lock.locked())
    print("trainer: is worker 0 still there?", worker.is_alive())
    worker.kill()
