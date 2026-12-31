"""Lesson 5: context switches counted by the kernel, for each program: gave the CPU up itself (voluntary), or was stopped (forced).
RUN: box -c 1 -C 8 -- python3 s05_switches.py"""
import multiprocessing as mp, os, time


def switches():
    lines = dict(l.split(':', 1) for l in open('/proc/self/status').read().splitlines())
    return int(lines['voluntary_ctxt_switches']), int(lines['nonvoluntary_ctxt_switches'])


def busy():
    end = time.perf_counter() + 2
    while time.perf_counter() < end: pass


def sleepy():
    for _ in range(200): time.sleep(0.01)


def ping(r, w, first):                                   # one byte there and back, 1,000 times
    if first: os.write(w, b'x')
    for _ in range(1000): os.read(r, 1); os.write(w, b'x')


def program(name, work, *args):
    v0, f0 = switches(); c0, t0 = time.process_time(), time.perf_counter()
    work(*args)
    v1, f1 = switches()
    print(f'  {name:10} voluntary {v1 - v0:5}  forced {f1 - f0:5}  CPU time {time.process_time() - c0:.2f} s of {time.perf_counter() - t0:.2f} s', flush=True)


def together(title, *programs):
    print(title, flush=True)
    ps = [mp.Process(target=program, args=p) for p in programs]
    for p in ps: p.start()
    for p in ps: p.join()


together('one busy program alone, 2 s', ('trainer', busy))
together('two busy programs on one CPU, 2 s', ('trainer', busy), ('evaluator', busy))
together('a busy one and one that sleeps 200 times for 10 ms', ('trainer', busy), ('notebook', sleepy))
(a, b), (c, d) = os.pipe(), os.pipe()
together('two that wait for each other, 1,000 rounds', ('trainer', ping, a, d, False), ('evaluator', ping, c, b, True))
