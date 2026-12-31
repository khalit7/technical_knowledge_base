import os, sys, time
if sys.argv[1] == 'write':
    with open('/mnt/a.txt', 'w') as f:           # written, nothing more
        f.write('hello')
    with open('/mnt/b.txt', 'w') as f:           # written, then waited until it is on the disk
        f.write('hello')
        f.flush()
        os.fsync(f.fileno())
    print('both files read back:', open('/mnt/a.txt').read(), open('/mnt/b.txt').read(), flush=True)
    print('CUT NOW', flush=True); time.sleep(30)
else:
    for n in 'ab':
        p = f'/mnt/{n}.txt'
        print(n + '.txt:', f'{os.path.getsize(p)} bytes, {open(p).read()!r}' if os.path.exists(p) else 'does not exist')
