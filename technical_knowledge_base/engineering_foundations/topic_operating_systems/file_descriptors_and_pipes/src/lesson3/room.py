# a writer sleeps at a full pipe; the reader takes out more and more: when does the writer go on?
import os, time
read_end, write_end = os.pipe()
os.write(write_end, bytes(65536))
child = os.fork()
if child == 0:
    os.write(write_end, b"x")
    os._exit(0)
taken = 0
for n in (1, 4094, 1):
    time.sleep(.3)
    taken += len(os.read(read_end, n))
    time.sleep(.3)
    print(taken, "bytes read: the writer", "has gone on" if os.waitpid(child, os.WNOHANG)[0] else "still sleeps", flush=True)
