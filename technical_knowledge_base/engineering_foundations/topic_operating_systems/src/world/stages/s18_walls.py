"""Lesson 18: seven walls, one after another, around the same untrusted program. Each wall stops one more thing.
RUN: guest -- 'python3 s18_walls.py'"""
import ctypes, os, socket, subprocess, sys

libc = ctypes.CDLL(None, use_errno=True)
WALLS = ['user', 'files', 'network', 'process view', 'memory limit', 'process limit', 'filter']
KEYS = ['key', 'files', 'network', 'others', 'memory', 'processes', 'syscall']
WHAT = ["read root's key", "change another job's results", 'reach a service on this machine', 'signal another program', 'take 500 MB', 'start 200 processes', 'ask the kernel for a new user namespace']


def ok(r):
    if r: raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))


def run(walls):
    r, w = os.pipe()
    if os.fork() == 0:
        if 'memory limit' in walls or 'process limit' in walls: open('/sys/fs/cgroup/box/cgroup.procs', 'w').write(str(os.getpid()))
        open('/sys/fs/cgroup/box/memory.max', 'w').write('200000000' if 'memory limit' in walls else 'max'); open('/sys/fs/cgroup/box/pids.max', 'w').write('50' if 'process limit' in walls else 'max')
        if 'network' in walls: os.unshare(os.CLONE_NEWNET)                 # only its own network, with nothing in it
        if 'process view' in walls:
            os.unshare(os.CLONE_NEWPID)
            if os.fork(): os.wait(); os._exit(0)
        if 'files' in walls or 'process view' in walls:
            os.unshare(os.CLONE_NEWNS); ok(libc.mount(b'none', b'/', None, 16384 | 1 << 18, None))
            if 'process view' in walls: ok(libc.mount(b'proc', b'/proc', b'proc', 0, None))
            if 'files' in walls: ok(libc.mount(b'none', b'/srv', b'tmpfs', 1, None))       # an empty folder, read only, lies over the shared one
        if 'user' in walls: os.setgroups([]); os.setgid(1000); os.setuid(1000)
        if 'filter' in walls:                                                             # a list of system calls that are answered with "not permitted"
            sc = ctypes.CDLL('libseccomp.so.2'); sc.seccomp_init.restype = ctypes.c_void_p; f = ctypes.c_void_p(sc.seccomp_init(0x7fff0000))
            for name in (b'unshare', b'setns', b'mount', b'ptrace', b'bpf', b'keyctl', b'io_uring_setup'): sc.seccomp_rule_add(f, 0x00050000 | 1, sc.seccomp_syscall_resolve_name(name), 0)
            assert sc.seccomp_load(f) == 0
        os.dup2(w, 1); os.close(r); os.close(w); os.execv(sys.executable, ['python3', '/tmp/untrusted.py', str(victim.pid)])
    os.close(w); out = b''
    while part := os.read(r, 4096): out += part
    os.close(r); os.wait(); return dict(l.split(' ', 1) for l in out.decode().splitlines())


open('/tmp/untrusted.py', 'w').write(open('s18_untrusted.py').read()); open('/root/key', 'w').write('secret'); os.chmod('/root/key', 0o600); os.chmod('/root', 0o755)
open('/srv/results.csv', 'w').write('0.91\n'); os.chmod('/srv/results.csv', 0o666)
service = socket.create_server(('127.0.0.1', 9000)); victim = subprocess.Popen(['sleep', '200'], user=1000)
open('/sys/fs/cgroup/cgroup.subtree_control', 'w').write('+memory +pids'); os.mkdir('/sys/fs/cgroup/box')
print('W = worked, - = stopped' + ' ' * 21 + ' '.join(str(i) for i in range(len(WALLS) + 1)) + '   what stops it')
table = [run(WALLS[:n]) for n in range(len(WALLS) + 1)]
for i, (k, what) in enumerate(zip(KEYS, WHAT)): print(f"{what:44}" + ' '.join('W' if t[k] == 'WORKED' else '-' for t in table) + f"   {next(n for n, t in enumerate(table) if t[k] != 'WORKED')} {WALLS[i]}: {table[-1][k]}")
print('worked:'.ljust(44) + ' '.join(str(sum(v == 'WORKED' for v in t.values())) for t in table)); victim.kill()
