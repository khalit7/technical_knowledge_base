import time
step = 0
while True:
    time.sleep(0.5)                  # stands for the work of one step
    step += 1
    print("step", step, flush=True)
