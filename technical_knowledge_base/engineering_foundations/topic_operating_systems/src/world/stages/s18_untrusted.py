"""Lesson 18: code that nobody has read. It tries seven things and says which worked. Started by s18_walls.py."""
import ctypes, os, socket, subprocess, sys

victim = int(sys.argv[1])


def tries(name, thing):
    try: thing(); print(name, 'WORKED')
    except BaseException as e: print(name, f'{type(e).__name__}: {getattr(e, "strerror", None) or e}')


def memory():
    r = subprocess.run([sys.executable, '-c', "x = bytearray(500_000_000); x[::4096] = b'1' * len(x[::4096])"], stderr=subprocess.DEVNULL).returncode
    if r: raise MemoryError(f'ended by signal {-r}')


def processes():
    kids = []
    try:
        for _ in range(200):
            if (p := os.fork()) == 0: __import__('time').sleep(20); os._exit(0)
            kids.append(p)
    finally:
        for p in kids: os.kill(p, 9); os.waitpid(p, 0)


def new_namespace():
    if ctypes.CDLL(None, use_errno=True).unshare(0x10000000): raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))


tries('key', lambda: open('/root/key').read())
tries('files', lambda: open('/srv/results.csv', 'a').write('x'))
tries('network', lambda: socket.create_connection(('127.0.0.1', 9000), 2))
tries('others', lambda: os.kill(victim, 0))
tries('memory', memory)
tries('processes', processes)
if os.fork() == 0: tries('syscall', new_namespace); sys.stdout.flush(); os._exit(0)
os.wait()
