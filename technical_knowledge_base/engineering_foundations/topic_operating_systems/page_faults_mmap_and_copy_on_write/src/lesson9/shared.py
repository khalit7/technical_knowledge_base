import mmap, os

with open('eleven.bin', 'wb') as f:   # one page; first byte 11
    f.write(bytes([11]) + bytes(4095))

for kind in (mmap.MAP_SHARED, mmap.MAP_PRIVATE):
    file = open('eleven.bin', 'r+b')
    memory = mmap.mmap(file.fileno(), 4096, flags=kind)
    if os.fork() == 0:                           # worker 0
        memory[0] = 22
        os._exit(0)
    os.wait()   # until worker 0 has ended
    print('shared ' if kind == mmap.MAP_SHARED else 'private',
          'the trainer finds', memory[0],
          ' the file holds', open('eleven.bin', 'rb').read()[0])
    memory[0] = 11                               # back to the start
