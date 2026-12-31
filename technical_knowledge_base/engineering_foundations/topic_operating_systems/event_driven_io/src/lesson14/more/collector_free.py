"""The collector of the opening and of sections 2 and 8: N jobs, each with its own connection; one job process plays them all and sends 50 lines every 20 ms, 5,000 in all.
python3 collector.py threads|loop N [none|here|thread|process]    what is done with line 1,000: nothing special, or a report that computes for about a second: in the same thread, in a helper thread, in a helper process
Needs ulimit -n above 2 N + 20. The jobs' lines carry the time at which they were sent; "waited" is the time until the collector has read them."""
import multiprocessing, os, resource, select, socket, sys, threading, time

mode, N, slow = sys.argv[1], int(sys.argv[2]), (sys.argv[3:] + ['none'])[0]
ROUNDS, SPEAK = 100, 50; LINES = ROUNDS * SPEAK


def report(): return sum(i * i for i in range(40_000_000))
def free(): return int(next(l.split()[1] for l in open('/proc/meminfo') if l.startswith('MemFree')))
def status(key): return int(next(l.split()[1] for l in open('/proc/self/status') if l.startswith(key)))
def kernel_stacks(): return int(next(l.split()[1] for l in open('/proc/meminfo') if l.startswith('KernelStack')))
def switches(): return resource.getrusage(resource.RUSAGE_SELF).ru_nvcsw


waited = []
def handle(text):
    waited.append(time.monotonic() - float(text.split()[0]))
    if len(waited) == 1000 and slow != 'none':
        if slow == 'here': report()
        elif slow == 'thread': threading.Thread(target=report).start()
        else: multiprocessing.get_context('fork').Process(target=report).start()


door = socket.create_server(('127.0.0.1', 0), backlog=4096); ready_r, ready_w = os.pipe()
if os.fork() == 0:                                                         # the jobs
    jobs = [socket.create_connection(door.getsockname()) for _ in range(N)]; os.read(ready_r, 1); t = time.monotonic()
    for i in range(ROUNDS):
        t += .02; time.sleep(max(0, t - time.monotonic()))
        for k in range(SPEAK): jobs[(i * 997 + k * 101) % N].sendall(f'{time.monotonic():.6f} step 50 loss 2.17\n'.ljust(64).encode())
    time.sleep(3); os._exit(0)

m0, k0, t0 = status('VmRSS'), kernel_stacks(), time.monotonic(); conns = [door.accept()[0] for _ in range(N)]; done = threading.Event()
if mode == 'threads':
    m0 = status('VmRSS'); F0 = free()
    def serve(c):
        while text := c.recv(6400):
            for i in range(0, len(text), 64): handle(text[i:i + 64])
            if len(waited) >= LINES: done.set()
    for c in conns: threading.Thread(target=serve, args=(c,), daemon=True).start()
else:
    m0 = status('VmRSS'); F0 = free(); waiting = select.epoll(); at = {}
    for c in conns: waiting.register(c, select.EPOLLIN); at[c.fileno()] = c
time.sleep(3); print('free memory used', F0-free(), 'KB for', N, mode); m1, k1, threads, s0 = status('VmRSS'), kernel_stacks(), status('Threads'), switches(); os.write(ready_w, b'x')
if mode == 'threads': done.wait(30)
else:
    while len(waited) < LINES:
        for n, what in waiting.poll():
            text = at[n].recv(6400)
            for i in range(0, len(text), 64): handle(text[i:i + 64])
s1 = switches(); w = sorted(waited)
mb = lambda kb: f'{kb * 1.024e-3:.1f} MB'                                  # /proc counts in units of 1,024 bytes
print(f"threads {threads:,}, memory {mb(m1 - m0 + k1 - k0)}; lines {len(waited):,}, longest wait {w[-1] * 1e3:.0f} ms", flush=True)
print(f"  own memory {mb(m1 - m0)}, kernel stacks {mb(k1 - k0)}, switches {s1 - s0:,}, middle wait {w[len(w) // 2] * 1e3:.2f} ms, waited over 100 ms: {sum(x > .1 for x in w):,}", flush=True)
os._exit(0)
