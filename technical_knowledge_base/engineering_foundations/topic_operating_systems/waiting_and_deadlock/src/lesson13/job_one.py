import threading, time

both = threading.Lock()    # for the weights and for the log

def step_thread():
    for step in range(1, 201):
        with both:
            time.sleep(0.005)               # computes new weights
            print("step", step)

def saver_thread():
    for i in range(3):
        time.sleep(0.2)
        with both:
            print("saving a checkpoint ...")
            time.sleep(0.02)                # copies the weights
            print("... saved")

threading.Thread(target=saver_thread).start()
step_thread()
