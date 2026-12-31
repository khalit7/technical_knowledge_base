import threading,time
lock=threading.Lock()
def f():
    while True:
        with lock: time.sleep(.05)
        time.sleep(.001)
threading.Thread(target=f,daemon=True).start(); time.sleep(.02)
