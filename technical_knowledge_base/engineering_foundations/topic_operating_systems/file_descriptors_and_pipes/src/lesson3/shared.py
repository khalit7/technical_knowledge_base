import mmap, os, struct
if os.fork() == 0:                              # worker 0
    f = open("/dev/shm/batch", "w+b")
    f.truncate(16)                              # 16 bytes long
    memory = mmap.mmap(f.fileno(), 16)
    memory[:] = struct.pack("4f", 0.5, 1.5, 2.5, 3.5)
    os._exit(0)
os.wait()
f = open("/dev/shm/batch", "r+b")
memory = mmap.mmap(f.fileno(), 16)
print("trainer sees", struct.unpack("4f", memory[:]))
os.unlink("/dev/shm/batch")                     # delete the file
