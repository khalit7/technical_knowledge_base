import os
read_end, write_end = os.pipe()
os.write(write_end, b"row 0\n")
os.write(write_end, b"row 1\n")
print(os.read(read_end, 100))
