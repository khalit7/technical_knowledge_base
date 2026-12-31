"""python3 room.py ordered|shuffled: three epochs over big.bin (25,000 pages), page by page; bytes from the disk in each. Run in a group with a memory limit."""
import os, random, sys
def from_disk(): return int(open('/sys/block/vdb/stat').read().split()[2]) * 512
N, f = os.path.getsize('big.bin') // 4096, os.open('big.bin', os.O_RDONLY); random.seed(1); os.posix_fadvise(f, 0, 0, os.POSIX_FADV_RANDOM if sys.argv[1] == 'shuffled' else os.POSIX_FADV_NORMAL)
out = []
for epoch in range(4):
    pages = list(range(N))
    if sys.argv[1] == 'shuffled': random.shuffle(pages)
    b = from_disk()
    for p in pages: os.pread(f, 4096, p * 4096)
    out.append((from_disk() - b) / (N * 4096))
file = int(next(l for l in open('/sys/fs/cgroup/room/memory.stat') if l.startswith('file ')).split()[1])
print(f'{sys.argv[1]:9} memory limit {int(open("/sys/fs/cgroup/room/memory.max").read()) / 1e6:6.1f} MB, file {N * 4096 / 1e6:.1f} MB, from the disk, share of the file:', *[f'{x:.2f}' for x in out], f' room for the file at the end {file / 1e6:.1f} MB', flush=True)
