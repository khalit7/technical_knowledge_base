import ctypes

number = ctypes.c_int(11)
address = ctypes.addressof(number)
print('my number is at', hex(address))
for line in open('/proc/self/maps'):
    print(line, end='')
