import signal, time

def tell(number, frame):
    print("handler begins", flush=True)
    time.sleep(0.5)
    print("handler ends", flush=True)

signal.signal(signal.SIGTERM, tell)
start = time.monotonic()
time.sleep(2)
print(f"slept {time.monotonic() - start:.1f} s", flush=True)
