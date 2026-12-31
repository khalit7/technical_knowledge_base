import mmap, os, socket, struct
trainer_side, worker_side = socket.socketpair()
if os.fork() == 0:                              # worker 0
    other = open("rows.txt")            # so that the numbers differ
    f = open("/dev/shm/batch", "w+b")
    os.unlink("/dev/shm/batch")         # the name goes, the file stays
    f.truncate(16)
    mmap.mmap(f.fileno(), 16)[:] = struct.pack("4f", 0.5, 1.5, 2.5, 3.5)
    print("worker 0: my number is", f.fileno(), flush=True)
    socket.send_fds(worker_side, [b"a batch"], [f.fileno()])
    os._exit(0)
text, numbers, flags, sender = socket.recv_fds(trainer_side, 100, 1)
print("trainer:  got", text, "and my number is", numbers[0])
print("trainer sees", struct.unpack("4f", mmap.mmap(numbers[0], 16)[:]))
os.wait()
