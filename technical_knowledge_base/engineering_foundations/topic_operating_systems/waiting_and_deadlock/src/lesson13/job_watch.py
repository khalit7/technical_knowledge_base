import faulthandler, threading, time

model = threading.Lock()   # for whoever reads or changes the weights
log = threading.Lock()     # for whoever writes into the log

def step_thread():
    for step in range(1, 201):
        faulthandler.dump_traceback_later(10, exit=True)   # starts again at each step
        with model:
            time.sleep(0.005)               # computes new weights
            with log:
                print("step", step)

def saver_thread():
    for i in range(3):
        time.sleep(0.2)
        with log:
            print("saving a checkpoint ...")
            with model:
                time.sleep(0.02)            # copies the weights
            print("... saved")

threading.Thread(target=saver_thread).start()
step_thread()
