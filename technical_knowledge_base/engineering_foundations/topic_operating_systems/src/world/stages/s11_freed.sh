gcc -O2 -Wall -o /tmp/freed s11_freed.c; L=/usr/lib/x86_64-linux-gnu
echo "-- glibc's malloc ($(ldd --version | head -1))"
for k in 0 -1 1000 40 4; do /tmp/freed $k; done
echo '-- one block of 100 MB: a mapping of its own'
python3 -c "
import ctypes; c = ctypes.CDLL(None); c.malloc.restype = ctypes.c_void_p; c.malloc.argtypes = [ctypes.c_size_t]; c.free.argtypes = [ctypes.c_void_p]
r = lambda: int(open('/proc/self/statm').read().split()[1]) * 4096 / 1e6
a = r(); p = c.malloc(100_000_000); ctypes.memset(p, 1, 100_000_000); b = r(); c.free(p); print(f'resident +{b - a:.0f} MB, after free +{r() - a:.0f} MB')"
echo '-- two allocators, the same program, one block of 40 kept; 12 s later'
/tmp/freed 40 12 | sed 's/^/glibc     /'
LD_PRELOAD=$L/libjemalloc.so.2 /tmp/freed 40 12 | sed 's/^/jemalloc  /'
echo '-- and with every block freed'
/tmp/freed 0 12 | sed 's/^/glibc     /'
LD_PRELOAD=$L/libjemalloc.so.2 /tmp/freed 0 12 | sed 's/^/jemalloc  /'
MALLOC_CONF=background_thread:true LD_PRELOAD=$L/libjemalloc.so.2 /tmp/freed 0 25 | sed 's/^/jemalloc with its background thread  /'
