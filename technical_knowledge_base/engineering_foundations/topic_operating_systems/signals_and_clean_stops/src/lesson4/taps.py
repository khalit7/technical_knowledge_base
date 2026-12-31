import signal, time
taps = 0

def tap(number, frame):
    global taps
    taps += 1
    print("the handler runs, tap", taps, flush=True)

signal.signal(signal.SIGTERM, tap)
while True:
    time.sleep(1)
