"""Lesson 3: a batch travels from a worker to the trainer through a pipe.
RUN: box -- python3 s03_pipe.py"""
import os, struct


def table(who):                                          # what this process has open: number -> thing
    rows = []
    for n in sorted(map(int, os.listdir('/proc/self/fd'))):
        try: rows.append(f"{n} {os.readlink(f'/proc/self/fd/{n}').split(':')[0]}")
        except OSError: pass                             # the folder itself, closed again
    print(f'{who}: {rows}', flush=True)


read_end, write_end = os.pipe()
print(f'the pipe: read at {read_end}, write at {write_end}', flush=True)
if os.fork() == 0:
    os.close(read_end)
    table('worker 0')
    batch = struct.pack('4f', 0.5, 1.5, 2.5, 3.5)        # four numbers of 4 bytes
    os.write(write_end, batch)
    os._exit(0)                                          # the end of a process closes everything it had open
os.close(write_end)                                      # or the loop below never ends
table('trainer ')
while part := os.read(read_end, 1000):                   # an empty answer means: nobody can write any more
    print(f'trainer : {len(part)} bytes, {struct.unpack("4f", part)}')
print('trainer : end')
os.wait()
r, w = os.pipe(); os.set_blocking(w, False); n = 0       # how much fits when nobody reads?
try:
    while True: n += os.write(w, bytes(4096))
except BlockingIOError: print(f'a pipe holds {n:,} bytes; then the writer has to wait')
