"""Lesson 0: three programs, one CPU. Each one believes that it is alone.
RUN: box -c 1 -C 8 -- python3 s00_three_programs.py"""
import multiprocessing as mp, os, time

mine = [0]                                       # every program gets its own copy of this list, at the same address


def program(name, value, busy):
    mine[0] = value
    begin = time.perf_counter()
    while time.perf_counter() - begin < 3:
        if not busy:
            time.sleep(0.05)                     # the notebook waits for a key
    print(f'{name:10} CPU {os.sched_getaffinity(0)}  computed for {time.process_time():.2f} s of 3 s  my list is at {id(mine):#x} and holds {mine[0]}', flush=True)


programs = [mp.Process(target=program, args=a) for a in (('trainer', 11, True), ('evaluator', 22, True), ('notebook', 33, False))]
for p in programs: p.start()
for p in programs: p.join()
