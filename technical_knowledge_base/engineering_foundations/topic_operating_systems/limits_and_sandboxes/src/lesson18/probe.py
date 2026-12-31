"""Seven system calls: which are refused? Run in a container (Docker's filter) and as an ordinary user in the virtual machine (no filter). Nothing is changed: each call only asks for something of its own, or passes empty inputs."""
import ctypes, os
L = ctypes.CDLL(None, use_errno=True)
def call(name, nr, *a):
    if os.fork() == 0:
        r = L.syscall(ctypes.c_long(nr), *[ctypes.c_long(x) for x in a]); e = ctypes.get_errno()
        print(f'{name:18}', 'works' if r >= 0 else f'error {e}: {os.strerror(e)}', flush=True); os._exit(0)
    os.wait()
print([l.split()[1] for l in open('/proc/self/status') if l.startswith(('Uid', 'CapEff', 'Seccomp:'))], flush=True)
call('getppid', 110); call('unshare (user)', 272, 0x10000000); call('io_uring_setup', 425, 4, 0); call('keyctl', 250, 0, -3, 0); call('perf_event_open', 298, 0, 0, -1, -1, 0); call('userfaultfd', 323, 1)
