import os

MB = 1_000_000

def show(what):
    n = dict(line.split() for line in open('/sys/fs/cgroup/memory.stat'))
    own, shm = int(n['anon']) / MB, int(n['shmem']) / MB
    files = int(n['file']) / MB - shm            # 'file' counts both
    kernel = int(n['kernel']) / MB               # the kernel's bookkeeping
    print(f'{what:25} own {own:3.0f} files {files:3.0f} shm {shm:3.0f} '
          f'kernel {kernel:2.0f}', flush=True)

a = b'a' * (200 * MB)
show('200 MB of its own')
with open('/tmp/shard.bin', 'wb') as f:
    for _ in range(600):
        f.write(bytes(MB))
    os.fsync(f.fileno())                         # until it is on the disk
show('a file of 600 MB written')
b = b'b' * (150 * MB)
show('150 MB more of its own')
with open('/dev/shm/batch', 'wb') as f:
    f.write(bytes(100 * MB))
show('100 MB in /dev/shm')
c = b'c' * (100 * MB)
show('100 MB more of its own')
