import os
size = 38_535_168                               # one batch of 64 pictures
read_end, write_end = os.pipe()
if os.fork() == 0:
    os.close(read_end)
    data = memoryview(bytes(size))
    while data:
        data = data[os.write(write_end, data):]
    os._exit(0)
os.close(write_end)
reads = total = 0
while part := os.read(read_end, 1_000_000):
    reads += 1
    total += len(part)
print(f"{total:,} bytes in {reads:,} reads")
