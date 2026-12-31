import os

new = b'new!' * 250_000
# the old file, 1,000,000 bytes long
f = open('ckpt', 'r+b')
f.write(new)
f.flush()
# here we make the disk fail
input()
for attempt in (1, 2):
    try:
        os.fsync(f.fileno())
        print('fsync', attempt, 'reports no error')
    except OSError as error:
        print('fsync', attempt, error)
