"""How many descriptors does the kernel look at? N pipes; 1,000 times: a byte comes into one of them, we ask which is ready, and read it. python3 walk.py poll|epoll|select N
in_guest.sh counts the calls of the kernel's function pipe_poll ("is this pipe ready?") for this process with bpftrace."""
import os, resource, select, sys

mode, N = sys.argv[1], int(sys.argv[2]); resource.setrlimit(resource.RLIMIT_NOFILE, (30000, 30000))
pipes = [os.pipe() for _ in range(N)]
if mode != 'select':
    waiting = select.poll() if mode == 'poll' else select.epoll()
    for r, w in pipes: waiting.register(r, select.POLLIN)
if len(sys.argv) > 3: raise SystemExit                       # only the registering
for i in range(1000):
    r, w = pipes[i * 7919 % N]; os.write(w, b'x')
    found = select.select([r for r, w in pipes], [], [])[0] if mode == 'select' else [n for n, what in waiting.poll()]
    assert found == [r]; os.read(r, 1)
