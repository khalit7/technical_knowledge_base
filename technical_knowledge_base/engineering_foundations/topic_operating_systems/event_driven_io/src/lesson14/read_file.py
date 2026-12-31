"""Does "do not wait" help with an ordinary file? 100 MB, not in memory. Runs in the virtual machine, after dropping the kernel's copies of files."""
import os, resource, sys
f = os.open(sys.argv[1], os.O_RDONLY); os.set_blocking(f, False)
a = resource.getrusage(resource.RUSAGE_SELF); n = 0
while part := os.read(f, 1_000_000): n += len(part)
b = resource.getrusage(resource.RUSAGE_SELF)
print(f"read {n:,} bytes, never 'not yet'; {(b.ru_inblock - a.ru_inblock) * 512:,} bytes came from the disk; fell asleep {b.ru_nvcsw - a.ru_nvcsw:,} times")
