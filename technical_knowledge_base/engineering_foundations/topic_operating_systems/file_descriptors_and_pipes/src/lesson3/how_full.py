import os
read_end, write_end = os.pipe()
os.set_blocking(write_end, False)
total = 0
try:
    while True:
        total += os.write(write_end, b"x")
except BlockingIOError as e:
    print(e)
print(f"{total:,} bytes fit into the pipe")
