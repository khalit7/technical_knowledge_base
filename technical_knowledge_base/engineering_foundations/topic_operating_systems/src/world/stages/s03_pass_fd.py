"""Lesson 3: a worker opens a file and hands the open file to the trainer. The numbers differ, the open file is one.
RUN: box -- python3 s03_pass_fd.py"""
import os, socket

open('/tmp/data.txt', 'w').write('row 0\nrow 1\nrow 2\n')
to_trainer, to_worker = socket.socketpair()
if os.fork() == 0:
    for _ in range(3): os.open('/dev/null', os.O_RDONLY)  # so that the numbers differ
    f = os.open('/tmp/data.txt', os.O_RDONLY)
    print(f'worker 0: open at number {f}, I read {os.read(f, 6)}', flush=True)
    socket.send_fds(to_trainer, [b'here'], [f])
    os._exit(0)
_, fds, _, _ = socket.recv_fds(to_worker, 10, 1)
os.wait()
print(f'trainer : got it at number {fds[0]}, {os.readlink(f"/proc/self/fd/{fds[0]}")}; I read on: {os.read(fds[0], 6)}')
