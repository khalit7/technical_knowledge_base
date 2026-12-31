import os, sys

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

size, count = int(sys.argv[1]), int(sys.argv[2])
records = [os.urandom(1000) for i in range(200_000)]
records = records[::10]                      # holes of nine records
before = resident()
more = [os.urandom(size) for i in range(count)]
print(f'{count:7,} x {size:6,} bytes: '
      f'{resident() - before:4.0f} MB more in frames')
