import os, sys, time
# replaces ckpt (60 MB) without any fsync, waits, and asks for the power cut
new = b'new!' * 15_000_000
with open('ckpt.tmp', 'wb', buffering=0) as f:
    f.write(new)
os.rename('ckpt.tmp', 'ckpt')
time.sleep(float(sys.argv[1]))
print('CUT' + 'NOW', flush=True)
time.sleep(5)
