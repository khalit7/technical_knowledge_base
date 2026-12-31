import mmap, os, signal, time

MB = 1_000_000

def memory(pid):   # three numbers from the kernel's sum over all pages
    n = {}
    for line in open(f'/proc/{pid}/smaps_rollup'):
        if line.startswith(('Rss:', 'Pss:', 'Private')):
            name, kb = line.split()[:2]
            n[name] = int(kb) * 1024 / MB
    return n['Rss:'], n['Pss:'], n['Private_Clean:'] + n['Private_Dirty:']

data = mmap.mmap(-1, 200 * MB, flags=mmap.MAP_PRIVATE | mmap.MAP_ANONYMOUS)
data.write(b'x' * (200 * MB))                    # the trainer's data
people = [('trainer', os.getpid())]
for name, changes in (('worker 0', 20 * MB), ('worker 1', 40 * MB)):
    pid = os.fork()
    if pid == 0:                                 # the worker
        data[:changes] = b'y' * changes          # changes its first MBs
        signal.pause()                           # and waits
    people.append((name, pid))
time.sleep(2)

total = [0, 0, 0]
print('            resident      share        own')
for name, pid in people:
    m = memory(pid)
    total = [a + b for a, b in zip(total, m)]
    print(f'{name:10}' + ''.join(f'{x:8.0f} MB' for x in m))
print('added up  ' + ''.join(f'{x:8.0f} MB' for x in total))
used = int(open('/sys/fs/cgroup/memory.current').read()) / MB
print(f'the container uses {used:.0f} MB')
for name, pid in people[1:]:
    os.kill(pid, signal.SIGKILL)
