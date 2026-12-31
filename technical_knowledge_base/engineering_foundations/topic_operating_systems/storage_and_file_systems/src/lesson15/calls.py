"""python3 calls.py BYTES|whole: data.bin read in order, BYTES in each call (whole: one f.read() for the file); requests to the disk."""
import os, sys
def disk(): return int(open('/sys/block/vdb/stat').read().split()[0])
r, n = disk(), 0
if sys.argv[1] == 'whole': n = len(open('data.bin', 'rb').read()) and 1
else:
    f = os.open('data.bin', os.O_RDONLY)
    while os.read(f, int(sys.argv[1])): n += 1
print(f'{sys.argv[1]:>9} bytes in a call: {n:5,} calls, {disk() - r:3} requests')
