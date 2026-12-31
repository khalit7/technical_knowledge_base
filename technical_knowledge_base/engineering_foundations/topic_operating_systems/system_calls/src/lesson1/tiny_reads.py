import os, sys
size = int(sys.argv[1])
f = open('big.bin', 'rb', buffering=0)
calls = 0
while f.read(size):
    calls += 1
t = os.times()
print(f'{size:9,} bytes at a time: {calls + 1:9,} read calls, user {t.user:.2f} s, system {t.system:.2f} s')
