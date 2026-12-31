"""For gdb: the number that the kernel gives back when missing.py opens a file that does not exist."""
import gdb
gdb.execute('set debuginfod enabled off'); gdb.execute('catch syscall openat', to_string=True); gdb.execute('run', to_string=True)
while True:
    p = int(gdb.parse_and_eval('$rsi'))
    try: name = gdb.selected_inferior().read_memory(p, 11).tobytes()
    except gdb.MemoryError: name = b''
    gdb.execute('continue', to_string=True)                        # to the return of this call
    if name == b'config.yaml': break
    gdb.execute('continue', to_string=True)                        # to the next call
v = int(gdb.parse_and_eval('$rax')); print('openat("config.yaml") returned', v - 2**64 if v >= 2**63 else v)
