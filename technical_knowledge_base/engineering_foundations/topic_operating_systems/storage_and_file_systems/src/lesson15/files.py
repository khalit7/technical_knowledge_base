"""python3 files.py make | read one_file|ten_shards|many_files ordered|shuffled. The same 10,000 rows of 1,024 bytes in three layouts."""
import os, random, sys

def disk():
    n = open('/sys/block/vdb/stat').read().split()
    return int(n[0]), int(n[2]) * 512

def paths(kind):
    if kind == 'one_file': return ['data.bin']
    if kind == 'ten_shards': return [f'shards/{i}.bin' for i in range(10)]
    return [f'rows/{i:05d}.bin' for i in range(10_000)]

if sys.argv[1] == 'make':
    data = open('data.bin', 'rb').read()
    for kind in ('ten_shards', 'many_files'):
        P = paths(kind); os.makedirs(os.path.dirname(P[0]), exist_ok=True); n = len(data) // len(P)
        for i, p in enumerate(P):
            with open(p, 'wb') as f: f.write(data[i * n:(i + 1) * n])
else:
    P = paths(sys.argv[2])
    if sys.argv[3] == 'shuffled': random.seed(1); random.shuffle(P)
    (r0, b0), total = disk(), 0
    for p in P:
        with open(p, 'rb') as f: total += len(f.read())
    r1, b1 = disk()
    print(f'{sys.argv[2]:10} {sys.argv[3]:8} {len(P):6,} files, {total:,} bytes wanted, {r1 - r0:6,} requests, {b1 - b0:11,} bytes from the disk', flush=True)
