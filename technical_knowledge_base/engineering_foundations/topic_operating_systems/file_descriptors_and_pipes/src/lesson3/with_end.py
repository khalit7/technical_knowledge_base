import os
read_end, write_end = os.pipe()
if os.fork() == 0:                          # worker 0
    os.close(read_end)                      # worker 0 only writes
    os.write(write_end, b"the last batch")
    os._exit(0)
os.close(write_end)                         # the trainer only reads
while True:
    data = os.read(read_end, 100)
    print("trainer got", data, flush=True)
    if data == b"":
        break
print("trainer: that was all")
os.wait()                                   # read first, then wait
