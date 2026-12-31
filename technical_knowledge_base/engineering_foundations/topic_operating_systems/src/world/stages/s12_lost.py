"""Lesson 12: the lost addition in Python 3.14, the same program with the global lock (GIL) and without it (the free-threaded build).
RUN: plain bash s12_lost_run.sh"""
import sys, threading

TIMES = 1_000_000
counter, lock = 0, threading.Lock()


def plain():                                             # WRONG in general; with the GIL it happens to come out right in this Python
    global counter
    for _ in range(TIMES): counter += 1


def with_a_call():                                       # WRONG: a function call between reading and writing lets the other thread in
    global counter
    for _ in range(TIMES): counter = int(counter) + 1


def locked():
    global counter
    for _ in range(TIMES):
        with lock: counter = int(counter) + 1


if __name__ == '__main__':
    for work in (plain, with_a_call, locked):
        got = []
        for _ in range(3):
            counter = 0; ts = [threading.Thread(target=work) for _ in range(2)]
            for t in ts: t.start()
            for t in ts: t.join()
            got.append(f'{counter:,}')
        print(f'  {work.__name__:12} of 2,000,000: ', '   '.join(got), flush=True)
