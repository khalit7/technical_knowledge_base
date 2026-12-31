import threading, time

model = threading.Lock()   # for whoever reads or changes the weights
log = threading.Lock()     # for whoever writes into the log

def step_thread():
    for step in range(1, 201):
        with model:
            time.sleep(0.005)               # computes new weights
            with log:
                print("step", step)

def saver_thread():
    for i in range(3):
        time.sleep(0.2)
        with log:
            print("saving a checkpoint ...")
            if not model.acquire(timeout=1):
                print("... no lock after 1 s, not saved")
                continue
            time.sleep(0.02)                # copies the weights
            model.release()
            print("... saved")

threading.Thread(target=saver_thread).start()
step_thread()
