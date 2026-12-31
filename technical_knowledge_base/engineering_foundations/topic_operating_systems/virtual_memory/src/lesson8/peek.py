import ctypes, sys

address = int(sys.argv[1], 16)
print('reading', hex(address), flush=True)
print(ctypes.c_int.from_address(address).value)
