"""Lesson 2: a loop that should start two workers. Without os._exit the first worker goes on in the loop and starts one of its own.
RUN: box -- python3 s02_two_forks.py"""
import os


def start(worker_leaves):
    top, (r, w) = os.getpid(), os.pipe()
    for worker in range(2):
        if os.fork() == 0 and worker_leaves:
            os.write(w, b'x'); os._exit(0)
    os.write(w, b'x')                                    # every process that comes here leaves one x
    while True:                                          # and waits for its own children
        try: os.wait()
        except ChildProcessError: break
    if os.getpid() != top: os._exit(0)
    print(f'worker leaves the loop: {worker_leaves!s:5}  processes: {len(os.read(r, 100))}', flush=True)


start(True)
start(False)
