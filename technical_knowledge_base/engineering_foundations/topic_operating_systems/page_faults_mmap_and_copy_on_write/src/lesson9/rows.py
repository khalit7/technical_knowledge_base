import mmap, os, sys
import numpy as np

how, wanted = sys.argv[1], int(sys.argv[2])
picks = np.random.default_rng(0).choice(400_000, wanted, replace=False).tolist()   # which rows, in shuffled order
table = np.memmap('big.bin', dtype=np.uint8, mode='r').reshape(400_000, 1024)      # 400,000 rows of 1,024 bytes
file = os.open('big.bin', os.O_RDONLY)

def from_disk():
    return next(int(line.split()[1]) for line in open('/proc/self/io') if line.startswith('read_bytes'))

if how == 'told':
    table._mmap.madvise(mmap.MADV_RANDOM)            # tell the kernel: I shall jump about
before = from_disk()
for i in picks:
    if how == 'read':
        row = os.pread(file, 1024, i * 1024)         # 1,024 bytes, from this position in the file
    else:
        row = table[i].copy()                        # touch the row
print(f'{how:6} {wanted:5,} rows: {from_disk() - before:11,} bytes from the disk')
