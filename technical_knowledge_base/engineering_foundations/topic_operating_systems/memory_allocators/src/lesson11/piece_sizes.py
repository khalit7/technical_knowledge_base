"""How large a piece each allocator really hands out for a record object of 1,033 bytes (malloc_usable_size; glibc adds 8 bytes of its own)."""
import ctypes
c = ctypes.CDLL(None); c.malloc.restype = ctypes.c_void_p; c.malloc.argtypes = [ctypes.c_size_t]; c.malloc_usable_size.restype = ctypes.c_size_t; c.malloc_usable_size.argtypes = [ctypes.c_void_p]
print('usable bytes for 1,033:', c.malloc_usable_size(c.malloc(1033)))
