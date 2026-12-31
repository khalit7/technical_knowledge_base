# tiny_vm.py: a whole virtual machine. Needs root and /dev/kvm: we ran it in a virtual machine
import ctypes, mmap, os, struct
from fcntl import ioctl

# the orders to the Linux kernel, and two answers (linux/kvm.h)
CREATE_VM, CREATE_CPU, RUN, RUN_SIZE = 0xAE01, 0xAE41, 0xAE80, 0xAE04
SET_MEMORY, GET_REGS, SET_REGS, GET_SREGS, SET_SREGS = 0x4020AE46, 0x8090AE81, 0x4090AE82, 0x8138AE83, 0x4138AE84
EXIT_IO, EXIT_HALT = 2, 5
REASON, PORT, BYTE_AT = (8, 4), (34, 2), (40, 8)     # where a number stands in the notes, and how many bytes it has

program = bytes.fromhex("""
    66 b9 a0 86 01 00   66 31 c0
    66 40   66 49   75 fa
    66 89 c3
    ba f8 03   b0 48 ee   b0 69 ee   b0 0a ee
    f4""")

kvm = os.open("/dev/kvm", os.O_RDWR)
vm = ioctl(kvm, CREATE_VM, 0)                          # a machine with nothing in it
memory = mmap.mmap(-1, 4096)                           # 4,096 bytes of OUR memory
memory[:len(program)] = program
where = ctypes.addressof(ctypes.c_char.from_buffer(memory))
ioctl(vm, SET_MEMORY, struct.pack("IIQQQ", 0, 0, 0x1000, 4096, where))   # become its memory, from 0x1000 on
cpu = ioctl(vm, CREATE_CPU, 0)                         # its only CPU
notes = mmap.mmap(cpu, ioctl(kvm, RUN_SIZE, 0))        # here the kernel writes why it came back
s = bytearray(312); ioctl(cpu, GET_SREGS, s); struct.pack_into("QIH", s, 0, 0, 0xFFFF, 0); ioctl(cpu, SET_SREGS, s)
ioctl(cpu, SET_REGS, struct.pack("18Q", *[0] * 16, 0x1000, 2))           # start at 0x1000

def note(where):                                       # one number out of the notes
    place, size = where
    return int.from_bytes(notes[place:place + size], "little")
def register_b():                                      # ask the kernel for the guest's registers; b is the second
    r = bytearray(144); ioctl(cpu, GET_REGS, r)
    return int.from_bytes(r[8:16], "little")

n = 0
while True:
    ioctl(cpu, RUN, 0)  # the guest runs, until ...
    n += 1
    if note(REASON) == EXIT_IO:  # ... it speaks to a device
        byte = notes[note(BYTE_AT)]
        print(f"VM exit {n}: the guest sends {repr(chr(byte))} to port {hex(note(PORT))}")
    elif note(REASON) == EXIT_HALT:  # ... it has nothing more to do
        print(f"VM exit {n}: the guest halts; it has counted to {register_b():,}")
        break
    else:
        raise SystemExit(f"VM exit {n}: reason {note(REASON)}")
