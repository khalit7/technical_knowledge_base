# filter.py: from now on, this process may not make folders
import ctypes, os, subprocess

lib = ctypes.CDLL("libseccomp.so.2")   # a C library for such filters
lib.seccomp_init.restype = ctypes.c_void_p
ALLOW = 0x7FFF0000                     # the answer "go on"
REFUSE = 0x00050001                    # the answer "error 1"

# whatever is not on the list: allowed
rules = ctypes.c_void_p(lib.seccomp_init(ALLOW))
for name in (b"mkdir", b"mkdirat"):
    number = lib.seccomp_syscall_resolve_name(name)
    lib.seccomp_rule_add(rules, REFUSE, number, 0)

os.mkdir("/tmp/a")
print("before the filter: /tmp/a made", flush=True)
lib.seccomp_load(rules)                # from here on the kernel uses it
try:
    os.mkdir("/tmp/b")
except OSError as e:
    print("after it:", e, flush=True)
subprocess.run(["mkdir", "/tmp/c"])    # a child has the filter too
