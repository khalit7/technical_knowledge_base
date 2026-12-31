import signal, sys, time
step_time, save_time = int(sys.argv[1]), int(sys.argv[2])
stop = False

def please_stop(number, frame):
    global stop, asked
    stop, asked = True, time.time()
    print(" 0 s: asked to stop, in the middle of a step", flush=True)

signal.signal(signal.SIGTERM, please_stop)
print("the step begins", flush=True)
while not stop:
    for second in range(step_time):
        time.sleep(1)
print(f"{time.time() - asked:2.0f} s: the step is done, saving begins", flush=True)
for part in range(1, save_time + 1):
    time.sleep(1)
    print(f"{time.time() - asked:2.0f} s: part {part} of {save_time} written", flush=True)
print("checkpoint complete", flush=True)
