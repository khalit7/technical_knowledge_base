import mmap, os, sys

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

def from_the_kernel(record):
    place = mmap.mmap(-1, len(record), mmap.MAP_PRIVATE)
    place[:] = record
    return place

def from_the_library(record):
    return record + b'!'                      # a new object, 1,001 bytes

way = from_the_kernel if sys.argv[1] == 'kernel' else from_the_library
record, before = os.urandom(1000), resident()
places = [way(record) for i in range(10_000)]
print(f'{sys.argv[1]:8} {resident() - before:5.1f} MB more in frames',
      flush=True)
os._exit(0)
