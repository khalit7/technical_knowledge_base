"""One line for each request of an in-order read: at which page the program was, and which pages the kernel ordered. Counted when the request is made (io.stat of the group), not when it is done."""
import os
DISK = open('/sys/block/vdb/dev').read().strip()

def ordered():
    s = [l for l in open('/sys/fs/cgroup/watch/io.stat') if l.startswith(DISK + ' ')]
    d = dict(x.split('=') for x in s[0].split()[1:]) if s else {}
    return int(d.get('rios', 0)), int(d.get('rbytes', 0)) // 4096

f, last, first = os.open('data.bin', os.O_RDONLY), ordered(), 0
for page in range(2500):
    os.pread(f, 4096, page * 4096)
    now = ordered()
    if now != last:
        n = now[1] - last[1]
        print(f'read of page {page}: {now[0] - last[0]} request, pages {first} to {first + n - 1} ({n})')
        first, last = first + n, now
print('requests', last[0], 'pages', last[1])
