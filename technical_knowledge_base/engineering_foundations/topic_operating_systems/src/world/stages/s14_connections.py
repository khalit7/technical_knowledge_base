"""Lesson 14: a log collector with 5,000 connections, 50 of which speak in each of 20 rounds: one thread that asks "which are ready?" against one thread for each connection.
RUN: guest -t 200 -- 'ulimit -n 20000; python3 s14_connections.py'"""
import os, resource, select, socket, threading, time

N, ROUNDS, SPEAK = 5_000, 20, 50


def epoll_server(s):
    ep = select.epoll(); ep.register(s, select.EPOLLIN); open_, got, asked, marks = {}, 0, 0, None
    while got < ROUNDS * SPEAK:
        asked += 1
        for number, _ in ep.poll():                      # sleeps until at least one is ready, returns only those
            if number == s.fileno(): c, _ = s.accept(); open_[c.fileno()] = c; ep.register(c, select.EPOLLIN)
            else: open_[number].recv(100); got += 1
        if len(open_) == N and marks is None: marks = asked, switches()
    return f'for the 1,000 messages: asked "which are ready?" {asked - marks[0]:,} times, voluntary switches {switches() - marks[1]:,}'


def thread_server(s):
    done, lock, got = threading.Event(), threading.Lock(), [0]
    def one(c):
        while c.recv(100):
            with lock: got[0] += 1
            if got[0] == ROUNDS * SPEAK: done.set()
    threading.stack_size(256 * 1024)
    for _ in range(N): c, _ = s.accept(); threading.Thread(target=one, args=(c,), daemon=True).start()
    time.sleep(0.5); before = switches(); done.wait(); return f'for the 1,000 messages: voluntary switches {switches() - before:,}'


def switches(): return resource.getrusage(resource.RUSAGE_SELF).ru_nvcsw
def status(*keys): return {k: int(v.split()[0]) for k, v in (l.split(':') for l in open('/proc/self/status') if l.startswith(keys))}
def kernel_stacks(): return int(next(l.split()[1] for l in open('/proc/meminfo') if l.startswith('KernelStack')))


for server in (epoll_server, thread_server):
    s = socket.create_server(('127.0.0.1', 0), backlog=4096); r, w = os.pipe(); k0 = kernel_stacks()
    if os.fork() == 0:                                   # the server is a process of its own
        m0 = status('VmRSS')['VmRSS']
        said = server(s); st = status('Threads', 'VmRSS')
        print(f"{server.__name__:14} {N:,} connections: threads {st['Threads']:5,}, own memory +{(st['VmRSS'] - m0) / 1000:.0f} MB, kernel stacks +{(kernel_stacks() - k0) / 1000:.0f} MB; {said}", flush=True)
        os._exit(0)
    conns = [socket.create_connection(s.getsockname()) for _ in range(N)]; time.sleep(1)
    for i in range(ROUNDS):
        for k in range(SPEAK): conns[(i * 997 + k * 101) % N].sendall(b'step 50 loss 2.169\n')
        time.sleep(0.02)
    os.wait(); s.close(); [c.close() for c in conns]
