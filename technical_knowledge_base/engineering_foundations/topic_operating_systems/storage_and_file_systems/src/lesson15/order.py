import os, random, sys

def disk():        # requests and bytes delivered by the disk /dev/vdb
    n = open('/sys/block/vdb/stat').read().split()
    return int(n[0]), int(n[2]) * 512

pages = list(range(2500))            # data.bin: 2,500 pages
if sys.argv[1] == 'shuffled':
    random.seed(1)
    random.shuffle(pages)
f = os.open('data.bin', os.O_RDONLY)
r0, b0 = disk()
for page in pages:
    os.pread(f, 4096, page * 4096)
r1, b1 = disk()
print(f'{sys.argv[1]}: {len(pages):,} read calls, '
      f'{r1 - r0:,} requests to the disk, {b1 - b0:,} bytes')
