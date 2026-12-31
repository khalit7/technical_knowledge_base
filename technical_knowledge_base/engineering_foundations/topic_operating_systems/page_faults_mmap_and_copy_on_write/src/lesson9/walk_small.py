# the same walk as read_a_list.py, over objects whose count Python does not change (None, small numbers; since 3.12)
import os

def own():
    return sum(int(line.split()[1]) * 1024 for line in open('/proc/self/smaps_rollup') if line.startswith(('Private_Clean', 'Private_Dirty')))

for name, data in (('floats', [i + 0.5 for i in range(1_000_000)]), ('numbers below 200', [i % 200 for i in range(1_000_000)]), ('None', [None] * 1_000_000)):
    if os.fork() == 0:
        before = own()
        for x in data:
            pass
        print(f'{name:18} {(own() - before) / 1e6:5.1f} MB more of its own', flush=True)
        os._exit(0)
    os.wait()
