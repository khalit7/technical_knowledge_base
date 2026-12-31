import os, struct
read_end, write_end = os.pipe()
if os.fork() == 0:                                  # worker 0
    batch = struct.pack("4f", 0.5, 1.5, 2.5, 3.5)
    os.write(write_end, batch)
    os._exit(0)
data = os.read(read_end, 1000)
print("trainer got", len(data), "bytes:", struct.unpack("4f", data))
os.wait()
