import ctypes

x = float('1234.5')
count = ctypes.c_uint32.from_address(id(x))      # its first 4 bytes
print(count.value)
y = x                                            # a second name for it
print(count.value)
del y
print(count.value)
