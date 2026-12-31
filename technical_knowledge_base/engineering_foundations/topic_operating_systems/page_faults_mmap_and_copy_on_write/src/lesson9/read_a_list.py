import os
import numpy as np

def own():   # bytes that only this process uses
    total = 0
    for line in open('/proc/self/smaps_rollup'):
        if line.startswith(('Private_Clean', 'Private_Dirty')):
            total += int(line.split()[1]) * 1024
    return total

as_list = [i + 0.5 for i in range(1_000_000)]    # a million objects
as_array = np.array(as_list)   # one object, a million numbers

for name, data in (('list', as_list), ('array', as_array)):
    if os.fork() == 0:                           # a new worker for each
        before = own()
        for x in data:                           # only read
            pass
        more = (own() - before) / 1e6
        print(f'{name:6} the worker has {more:5.1f} MB more of its own',
              flush=True)
        os._exit(0)
    os.wait()
