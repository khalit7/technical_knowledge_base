"""two_values.py again, as root in a virtual machine: there the kernel also tells the frame (/proc/self/pagemap: 8 bytes for each page, the low 55 bits are the frame)."""
import ctypes, os, time

number = ctypes.c_int(11)
address = ctypes.addressof(number)


def report(name):
    page, place = address // 4096, address % 4096
    with open('/proc/self/pagemap', 'rb') as f:
        f.seek(page * 8); entry = int.from_bytes(f.read(8), 'little')
    frame = entry & ((1 << 55) - 1)
    print(f'{name}: address {address} ({address:#x}) = page {page}, place {place}; frame {frame}; byte {frame * 4096 + place} of the memory; holds {number.value}', flush=True)


if os.fork() == 0:
    number.value = 22; report('evaluator'); time.sleep(2)
else:
    time.sleep(1); report('trainer'); os.wait()
