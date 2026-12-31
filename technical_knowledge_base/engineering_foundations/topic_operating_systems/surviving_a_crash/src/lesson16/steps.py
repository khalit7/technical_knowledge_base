"""Writes a new checkpoint over an old one in one of several ways, stops after step STOP, waits WAIT seconds and prints CUT: there the power is cut."""
import os, sys, time

way, stop, wait = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
old, new = b'old!' * 250_000, b'new!' * 250_000


def step(number, what):
    if number == stop:
        print(f'STEP {number} {what}', flush=True)
        time.sleep(wait)
        print('CUTNOW', flush=True)
        time.sleep(5)


with open('ckpt', 'wb') as f:
    f.write(old)
os.sync()
time.sleep(1)
step(0, 'nothing done yet')
if way == 'in-place':
    f = open('ckpt', 'wb', buffering=0)
    step(1, 'open')
    f.write(new[:500_000])
    step(2, 'write, first half')
    f.write(new[500_000:])
    step(3, 'write, second half')
    os.fsync(f.fileno())
    step(4, 'fsync')
else:
    f = open('ckpt.tmp', 'wb', buffering=0)
    step(1, 'open ckpt.tmp')
    f.write(new[:500_000])
    step(2, 'write, first half')
    f.write(new[500_000:])
    step(3, 'write, second half')
    if way != 'no-file-fsync':
        os.fsync(f.fileno())
        step(4, 'fsync of the file')
    f.close()
    os.rename('ckpt.tmp', 'ckpt')
    step(5, 'rename')
    if way != 'no-folder-fsync':
        folder = os.open('.', os.O_RDONLY)
        os.fsync(folder)
        step(6, 'fsync of the folder')
