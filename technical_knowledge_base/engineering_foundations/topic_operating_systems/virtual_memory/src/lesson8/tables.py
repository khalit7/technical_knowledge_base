"""How large are the page tables of a process that uses 1,000,000,000 bytes? (VmPTE in /proc/self/status, printed in units of 1,024 bytes)"""
import mmap


def status(key):
    for line in open('/proc/self/status'):
        if line.startswith(key): return int(line.split()[1]) * 1024


before = status('VmPTE'); print(f'before: {before:,} bytes of tables')
m = mmap.mmap(-1, 1_000_000_000, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS); m.madvise(mmap.MADV_NOHUGEPAGE)
print(f'1,000,000,000 bytes promised, none used: {status("VmPTE") - before:,} more')
m[500_000_000] = 1
print(f'one byte used: {status("VmPTE") - before:,} more')
for i in range(0, 1_000_000_000, 4096): m[i] = 1
print(f'all used: {status("VmPTE") - before:,} more')
