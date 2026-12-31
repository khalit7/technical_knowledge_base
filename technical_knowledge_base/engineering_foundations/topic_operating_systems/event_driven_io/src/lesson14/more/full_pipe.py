"""Non-blocking changes writes too: a full pipe answers EAGAIN."""
import os
r, w = os.pipe(); os.set_blocking(w, False); n = 0
try:
    while True: n += os.write(w, bytes(4096))
except BlockingIOError as e: print(n, "bytes, then:", e)
