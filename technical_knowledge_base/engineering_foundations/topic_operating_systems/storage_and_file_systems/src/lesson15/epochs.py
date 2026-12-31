import time

def from_disk():   # bytes the disk had to deliver for this process
    for line in open('/proc/self/io'):
        if line.startswith('read_bytes'):
            return int(line.split()[1])

for epoch in (1, 2, 3):
    before, start = from_disk(), time.perf_counter()
    with open('data.bin', 'rb') as f:
        while f.read(1024):        # one row, until the end
            pass
    seconds = time.perf_counter() - start
    print(f'epoch {epoch}: {seconds:.3f} s, '
          f'from the disk {from_disk() - before:>10,} bytes')
