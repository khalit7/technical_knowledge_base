import ctypes, time

number = ctypes.c_int(11)
address = ctypes.addressof(number)
print(hex(address), ctypes.c_int.from_address(address).value, flush=True)
time.sleep(60)
