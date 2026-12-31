"""Lesson 13: a fork copies the lock as it is, but only one thread: nobody is left in the worker to open it (WRONG on purpose).
RUN: box -- python3 s13_fork_with_lock.py"""
import multiprocessing as mp, os, threading, time

lock = threading.Lock()


def saver_thread():
    with lock: time.sleep(1)                             # holds the lock for one second


def work(): lock.acquire(); print(f'  worker 0 ({mp.get_start_method()}): got the lock', flush=True)


if __name__ == '__main__':
    for method in ('fork', 'spawn'):
        mp.set_start_method(method, force=True)
        print(method, flush=True); threading.Thread(target=saver_thread).start(); time.sleep(0.2)
        w = mp.Process(target=work); w.start(); w.join(4); time.sleep(1)
        state = open(f'/proc/{w.pid}/status').read().split('State:\t')[1].split('\n')[0] if w.is_alive() else 'ended'
        print(f'  after 5 s: worker 0 is {state}; threads in it: {len(os.listdir(f"/proc/{w.pid}/task")) if w.is_alive() else 0}; lock free in the trainer: {not lock.locked()}', flush=True)
        w.kill(); w.join()
