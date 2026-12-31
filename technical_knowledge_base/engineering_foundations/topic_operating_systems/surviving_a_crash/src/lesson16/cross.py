import os
open('ckpt.tmp', 'wb').write(b'new!')
os.rename('ckpt.tmp', '/dev/shm/ckpt')
