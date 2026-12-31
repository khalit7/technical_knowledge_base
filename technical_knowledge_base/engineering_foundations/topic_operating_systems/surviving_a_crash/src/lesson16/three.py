import os, sys, time
how = sys.argv[1]
f = open('note', 'wb')
f.write(b'x' * 1000)
if how in ('flush', 'fsync'):
    f.flush()
if how == 'fsync':
    os.fsync(f.fileno())
print('READY', how, flush=True)
time.sleep(60)
