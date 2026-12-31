import os

def memory(what):
    for line in open('/proc/self/status'):
        if line.startswith('VmRSS'):
            kb = int(line.split()[1])
    print(f'{what:32} {kb * 1024 / 1e6:5.0f} MB in frames')

memory('at the start')
records = [os.urandom(1000) for i in range(200_000)]
memory('200,000 records of 1,000 bytes')
records = records[::10]                      # keep every tenth
memory('nine of ten freed')
block = os.urandom(200_000_000)
memory('one block of 200,000,000 bytes')
del block
memory('the block freed')
