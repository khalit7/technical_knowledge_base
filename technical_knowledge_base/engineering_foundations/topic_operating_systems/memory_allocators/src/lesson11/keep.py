import ctypes, os, sys

def resident():
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            return int(line.split()[1]) * 1024 / 1e6

every = int(sys.argv[1])
start = resident()
records = [os.urandom(1000) for i in range(200_000)]
full = resident()
if every == 0:
    records = []                              # keep none
elif every == -1:
    records = records[-1:]                    # keep only the last
else:
    records = records[::every]
after = resident()
ctypes.CDLL(None).malloc_trim(0)              # give back what you can
trimmed = resident()
print(f'kept {len(records):6,}: '
      f'{full - start:4.0f} MB when full, {after - start:4.0f} after freeing, '
      f'{trimmed - start:4.0f} after malloc_trim')
