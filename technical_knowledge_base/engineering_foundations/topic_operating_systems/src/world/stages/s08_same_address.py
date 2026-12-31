"""Lesson 8: one address, two processes, two frames. Needs root of the kernel itself to see frame numbers, so it runs in the guest.
RUN: guest -- 'python3 s08_same_address.py'"""
import ctypes, mmap, os

PAGE = 4096
memory = mmap.mmap(-1, PAGE, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)   # one page of our own
address = ctypes.addressof(ctypes.c_char.from_buffer(memory))


def frame():                                                   # /proc/self/pagemap: 8 bytes per page, the low 55 bits are the frame number
    with open('/proc/self/pagemap', 'rb') as f: f.seek(address // PAGE * 8); return int.from_bytes(f.read(8), 'little') & ((1 << 55) - 1)


def show(who): print(f'{who:9} address {address:#x} = page {address // PAGE:,}, place {address % PAGE}: frame {frame():,}, content {memory[:6]!r}', flush=True)


memory[:6] = b'step 1'
show('trainer')
if os.fork() == 0:
    show('worker 0'); print('worker 0 writes', flush=True); memory[:6] = b'step 2'
    show('worker 0'); os._exit(0)
os.wait()
show('trainer')
