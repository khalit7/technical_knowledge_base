import numpy as np

def memory(what):
    for line in open('/proc/self/status'):
        if line.startswith(('VmSize', 'VmRSS')):
            name, kb = line.split()[:2]
            print(f'{what:20} {name:8} {int(kb) * 1024 / 1e6:9,.0f} MB')

memory('at the start')
a = np.zeros(10_000_000_000, dtype=np.uint8)     # 10 GB of zeros
memory('10 GB asked for')
a[:500_000_000] = 1   # write the first 500 MB
memory('500 MB written')
a[500_000_000:1_000_000_000] = 1                 # and the next 500 MB
memory('1,000 MB written')
