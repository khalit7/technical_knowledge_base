# WRONG on purpose: this program does not end
import os
read_end, write_end = os.pipe()
if os.fork() == 0:                          # worker 0
    os.write(write_end, b"the last batch")
    os._exit(0)
os.wait()                                   # worker 0 has ended
while True:
    data = os.read(read_end, 100)
    print("trainer got", data, flush=True)
    if data == b"":
        break
print("trainer: that was all")
