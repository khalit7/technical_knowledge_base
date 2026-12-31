import signal, time
stop = False

def please_stop(number, frame):
    global stop
    stop = True
    signal.signal(number, signal.SIG_DFL)   # a second one ends the program at once
    print("stopping after this step; press Ctrl-C again to end at once", flush=True)

signal.signal(signal.SIGINT, please_stop)
while not stop:
    time.sleep(5)                           # a long step
print("clean end")
