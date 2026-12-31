"""For gdb: runs hi up to the instruction 'syscall' of its write, shows the registers, does that one instruction, shows them again. Then the same for the openat of missing.py."""
import gdb
def show(names):
    for n in names: print(f'{n}  {int(gdb.parse_and_eval("$" + n)):#x}')
def ins(): return gdb.selected_frame().architecture().disassemble(int(gdb.parse_and_eval('$pc')))[0]['asm'].strip()
gdb.execute('set debuginfod enabled off'); gdb.execute('set breakpoint pending on')
gdb.execute('break write', to_string=True); gdb.execute('run', to_string=True)
n = 0
while ins() != 'syscall': gdb.execute('stepi', to_string=True); n += 1
print(f'instructions of the library before it: {n}'); print('next instruction:', ins()); show(['rax', 'rdi', 'rsi', 'rdx'])
print('bytes at the address in rsi:', bytes(gdb.selected_inferior().read_memory(int(gdb.parse_and_eval('$rsi')), 3)))
gdb.execute('stepi', to_string=True); print('after it:'); show(['rax'])
